"""
Risk-based authentication service for TechNova backend.

This module provides risk assessment for login attempts based on
device fingerprinting, geolocation, and behavioral analysis.
"""

import hashlib
from datetime import datetime, timedelta
from django.core.cache import cache
from django.utils import timezone
from core.logging import log_service_call, AuditLogger
from accounts.models import UserDevice


class RiskAssessmentService:
    """Service for risk-based authentication."""

    @staticmethod
    def _generate_device_hash(user_agent):
        """
        Generate device fingerprint hash from user agent.

        Args:
            user_agent (str): User agent string

        Returns:
            str: SHA256 hash of user agent
        """
        return hashlib.sha256(user_agent.encode()).hexdigest()

    @staticmethod
    def _get_location_from_ip(ip_address):
        """
        Get country code from IP address using GeoIP2.

        Args:
            ip_address (str): IP address

        Returns:
            str: Country code or 'UNKNOWN'
        """
        try:
            from django.contrib.gis.geoip2 import GeoIP2

            g = GeoIP2()
            location = g.city(ip_address)
            return location.get("country_code", "UNKNOWN")
        except Exception:
            # GeoIP lookup failed or not configured
            return "UNKNOWN"

    @staticmethod
    @log_service_call
    def calculate_risk(user, ip_address, user_agent):
        """
        Calculate risk score for login attempt.

        Risk factors:
        - New device (0.3)
        - New location (0.4)
        - Impossible travel (0.3)
        - Recent failed attempts (0.2)

        Args:
            user: User instance
            ip_address (str): Request IP address
            user_agent (str): Request user agent string

        Returns:
            float: Risk score between 0 and 1
        """
        risk_score = 0.0
        risk_factors = []

        # Check device fingerprint
        device_hash = RiskAssessmentService._generate_device_hash(user_agent)
        device_exists = UserDevice.objects.filter(
            user=user, device_hash=device_hash
        ).exists()

        if not device_exists:
            risk_score += 0.3
            risk_factors.append("new_device")

            # Create new device record
            country = RiskAssessmentService._get_location_from_ip(ip_address)
            UserDevice.objects.create(
                user=user,
                device_hash=device_hash,
                user_agent=user_agent,
                last_ip_address=ip_address,
                last_location=country,
                is_trusted=False,
            )
        else:
            # Update existing device
            device = UserDevice.objects.get(user=user, device_hash=device_hash)
            device.last_ip_address = ip_address
            device.last_seen = timezone.now()
            device.save(update_fields=["last_ip_address", "last_seen"])

        # Check geolocation
        current_country = RiskAssessmentService._get_location_from_ip(ip_address)
        last_location = cache.get(f"last_location:{user.id}")

        if (
            last_location
            and last_location != current_country
            and current_country != "UNKNOWN"
        ):
            risk_score += 0.4
            risk_factors.append("new_location")

        if current_country != "UNKNOWN":
            cache.set(f"last_location:{user.id}", current_country, 86400)  # 24h

        # Check for impossible travel
        last_login_data = cache.get(f"last_login:{user.id}")
        if last_login_data:
            last_login_time = last_login_data.get("time")
            last_login_country = last_login_data.get("country")

            if last_login_time and last_login_country:
                time_diff = (timezone.now() - last_login_time).total_seconds()

                # If login from different country within 1 hour, flag as impossible travel
                if (
                    time_diff < 3600
                    and last_login_country != current_country
                    and current_country != "UNKNOWN"
                ):
                    risk_score += 0.3
                    risk_factors.append("impossible_travel")

        # Store current login data
        cache.set(
            f"last_login:{user.id}",
            {"time": timezone.now(), "country": current_country, "ip": ip_address},
            86400,
        )  # 24h

        # Check failed login attempts
        security_profile = getattr(user, "security_profile", None)
        if security_profile and security_profile.failed_login_attempts > 0:
            risk_score += min(0.2, security_profile.failed_login_attempts * 0.05)
            risk_factors.append("recent_failed_attempts")

        # Cap risk score at 1.0
        risk_score = min(risk_score, 1.0)

        # Log risk assessment
        AuditLogger.log_auth_event(
            user=user,
            event_type="risk_assessment",
            success=True,
            ip_address=ip_address,
            details={
                "risk_score": risk_score,
                "risk_factors": risk_factors,
                "device_hash": device_hash,
                "location": current_country,
            },
        )

        return risk_score

    @staticmethod
    @log_service_call
    def trust_device(user, device_hash):
        """
        Mark a device as trusted.

        Args:
            user: User instance
            device_hash (str): Device fingerprint hash

        Returns:
            bool: True if device was marked as trusted
        """
        try:
            device = UserDevice.objects.get(user=user, device_hash=device_hash)
            device.is_trusted = True
            device.save(update_fields=["is_trusted"])
            return True
        except UserDevice.DoesNotExist:
            return False

    @staticmethod
    @log_service_call
    def get_user_devices(user):
        """
        Get all devices for a user.

        Args:
            user: User instance

        Returns:
            QuerySet: User's devices
        """
        return UserDevice.objects.filter(user=user).order_by("-last_seen")

    @staticmethod
    @log_service_call
    def remove_device(user, device_id):
        """
        Remove a device from user's trusted devices.

        Args:
            user: User instance
            device_id: Device UUID

        Returns:
            bool: True if device was removed
        """
        deleted_count, _ = UserDevice.objects.filter(user=user, id=device_id).delete()

        return deleted_count > 0

    @staticmethod
    @log_service_call
    def send_verification_code(user, ip_address):
        """
        Send verification code for high-risk login.

        Args:
            user: User instance
            ip_address (str): IP address

        Returns:
            str: Verification code (for testing, in production send via email)
        """
        from django.utils.crypto import get_random_string

        # Generate 6-digit code
        verification_code = get_random_string(6, allowed_chars="0123456789")

        # Store in cache with 10 minute expiry
        cache.set(f"risk_verify:{user.id}", verification_code, 600)

        # Send email
        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Verification Required - Unusual Login Activity",
            body=f"Your verification code is: {verification_code}\n\nThis code will expire in 10 minutes.",
        )

        AuditLogger.log_auth_event(
            user=user,
            event_type="verification_code_sent",
            success=True,
            ip_address=ip_address,
            details={"reason": "high_risk_login"},
        )

        return verification_code

    @staticmethod
    @log_service_call
    def verify_code(user, code):
        """
        Verify the verification code.

        Args:
            user: User instance
            code (str): Verification code

        Returns:
            bool: True if code is valid
        """
        stored_code = cache.get(f"risk_verify:{user.id}")

        if stored_code and stored_code == code:
            cache.delete(f"risk_verify:{user.id}")
            return True

        return False
