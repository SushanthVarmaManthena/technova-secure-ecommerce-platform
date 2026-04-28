"""
Multi-Factor Authentication (MFA) service for TechNova backend.

This module provides MFA operations including enrollment, verification,
and backup code management.
"""

import pyotp
import qrcode
from io import BytesIO
import base64
from django.core.cache import cache
from django.contrib.auth import get_user_model
from django.contrib.auth.hashers import make_password, check_password
from django.utils.crypto import get_random_string
from core.exceptions import AuthenticationError, ValidationError
from core.logging import log_service_call
from core.encryption import encryption_service
from accounts.models import MFABackupCode

User = get_user_model()


class MFAService:
    """Service for multi-factor authentication operations."""

    EMAIL_MFA_TTL_SECONDS = 300
    EMAIL_MFA_SETUP_CACHE_PREFIX = "email_mfa_setup"
    EMAIL_MFA_LOGIN_CACHE_PREFIX = "email_mfa"

    @staticmethod
    def _email_setup_cache_key(user_id):
        return f"{MFAService.EMAIL_MFA_SETUP_CACHE_PREFIX}:{user_id}"

    @staticmethod
    def _email_login_cache_key(user_id):
        return f"{MFAService.EMAIL_MFA_LOGIN_CACHE_PREFIX}:{user_id}"

    @staticmethod
    @log_service_call
    def enable_mfa(user):
        """
        Enable MFA for user and generate QR code.

        Args:
            user: User instance

        Returns:
            dict: QR code image (base64), secret, and backup codes

        Example:
            >>> result = MFAService.enable_mfa(user)
            >>> print(result['qr_code'])  # Base64 encoded QR code
            >>> print(result['backup_codes'])  # List of backup codes
        """
        # Generate TOTP secret
        secret = pyotp.random_base32()
        encrypted_secret = encryption_service.encrypt(secret)
        user.mfa_secret = encrypted_secret
        user.mfa_method = "app"
        user.mfa_enabled = False  # Will be enabled after verification
        user.save(update_fields=["mfa_secret", "mfa_method", "mfa_enabled"])

        # Generate QR code
        totp = pyotp.TOTP(secret)
        provisioning_uri = totp.provisioning_uri(
            name=user.email, issuer_name="TechNova"
        )

        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(provisioning_uri)
        qr.make(fit=True)

        img = qr.make_image(fill_color="black", back_color="white")
        buffer = BytesIO()
        img.save(buffer, format="PNG")
        qr_code = base64.b64encode(buffer.getvalue()).decode()

        # Generate backup codes
        backup_codes = [
            get_random_string(8, allowed_chars="0123456789") for _ in range(10)
        ]

        # Delete existing backup codes
        MFABackupCode.objects.filter(user=user).delete()

        # Store hashed backup codes
        for code in backup_codes:
            MFABackupCode.objects.create(user=user, code_hash=make_password(code))

        return {"qr_code": qr_code, "secret": secret, "backup_codes": backup_codes}

    @staticmethod
    @log_service_call
    def verify_and_enable_mfa(user, code):
        """
        Verify TOTP code and enable MFA.

        Args:
            user: User instance
            code (str): TOTP code from authenticator app

        Returns:
            bool: True if MFA was successfully enabled

        Raises:
            ValidationError: If TOTP code is invalid
        """
        if not user.mfa_secret:
            raise ValidationError(
                "MFA not initialized", details={"mfa": "not_initialized"}
            )

        # Decrypt the stored secret
        try:
            decrypted_secret = encryption_service.decrypt(user.mfa_secret)
        except Exception:
            raise ValidationError(
                "MFA secret is corrupted", details={"mfa": "corrupted"}
            )

        totp = pyotp.TOTP(decrypted_secret)
        if not totp.verify(code, valid_window=1):
            raise ValidationError("Invalid MFA code", details={"code": "invalid"})

        user.mfa_enabled = True
        user.save(update_fields=["mfa_enabled"])

        # Send notification email
        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="MFA Enabled",
            template_name="emails/mfa_enabled.html",
            context={
                "header_title": "MFA enabled",
                "first_name": user.first_name or user.email,
            },
        )

        return True

    @staticmethod
    @log_service_call
    def disable_mfa(user, password):
        """
        Disable MFA after password verification.

        Args:
            user: User instance
            password (str): User's password for verification

        Returns:
            bool: True if MFA was successfully disabled

        Raises:
            AuthenticationError: If password is invalid
        """
        if not user.check_password(password):
            raise AuthenticationError(
                "Invalid password", details={"password": "invalid"}
            )

        user.mfa_enabled = False
        user.mfa_secret = None
        user.save(update_fields=["mfa_enabled", "mfa_secret"])

        # Delete backup codes
        MFABackupCode.objects.filter(user=user).delete()

        # Send notification email
        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="MFA Disabled",
            template_name="emails/mfa_disabled.html",
            context={
                "header_title": "MFA disabled",
                "first_name": user.first_name or user.email,
            },
        )

        return True

    @staticmethod
    @log_service_call
    def verify_backup_code(user, code):
        """
        Verify and consume backup code.

        Args:
            user: User instance
            code (str): Backup code

        Returns:
            bool: True if backup code is valid
        """
        backup_codes = MFABackupCode.objects.filter(user=user, is_used=False)

        for backup_code in backup_codes:
            if check_password(code, backup_code.code_hash):
                backup_code.mark_as_used()
                return True

        return False

    @staticmethod
    @log_service_call
    def regenerate_backup_codes(user, password=None, skip_password_check=False):
        """
        Regenerate backup codes after password verification.

        Args:
            user: User instance
            password (str): User's password for verification (optional if skip_password_check=True)
            skip_password_check (bool): Skip password verification (e.g., after MFA verification)

        Returns:
            list: New backup codes

        Raises:
            AuthenticationError: If password is invalid
        """
        if not skip_password_check and not user.check_password(password):
            raise AuthenticationError(
                "Invalid password", details={"password": "invalid"}
            )

        if not user.mfa_enabled:
            raise ValidationError("MFA not enabled", details={"mfa": "not_enabled"})

        # Delete existing backup codes
        MFABackupCode.objects.filter(user=user).delete()

        # Generate new backup codes
        backup_codes = [
            get_random_string(8, allowed_chars="0123456789") for _ in range(10)
        ]

        # Store hashed backup codes
        for code in backup_codes:
            MFABackupCode.objects.create(user=user, code_hash=make_password(code))

        return backup_codes

    @staticmethod
    @log_service_call
    def get_backup_codes_status(user):
        """
        Get status of backup codes.

        Args:
            user: User instance

        Returns:
            dict: Backup codes status (total, used, available)
        """
        total = MFABackupCode.objects.filter(user=user).count()
        used = MFABackupCode.objects.filter(user=user, is_used=True).count()
        available = total - used

        return {"total": total, "used": used, "available": available}

    @staticmethod
    @log_service_call
    def enable_email_mfa(user):
        """
        Enable MFA via email (OTP sent to user's email).

        Args:
            user: User instance

        Returns:
            dict: Success message and initial OTP sent
        """
        code = get_random_string(6, allowed_chars="0123456789")

        # Persist method selection and keep setup OTP in cache (one-time, expires in 5 minutes)
        user.mfa_method = "email"
        user.mfa_enabled = False
        user.mfa_secret = None
        user.save(update_fields=["mfa_method", "mfa_enabled", "mfa_secret"])
        cache.set(
            MFAService._email_setup_cache_key(user.id),
            code,
            MFAService.EMAIL_MFA_TTL_SECONDS,
        )

        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Your TechNova MFA Code",
            template_name="emails/mfa_code.html",
            context={
                "header_title": "Your MFA Code",
                "first_name": user.first_name or user.email,
                "mfa_code": code,
                "code_purpose": "setup",
                "expires_minutes": 5,
            },
        )

        return {
            "message": "MFA code sent to your email",
            "method": "email",
            "expires_in": MFAService.EMAIL_MFA_TTL_SECONDS,
        }

    @staticmethod
    @log_service_call
    def verify_and_enable_email_mfa(user, code):
        """
        Verify email MFA code and enable MFA.

        Args:
            user: User instance
            code (str): MFA code from email

        Returns:
            bool: True if MFA was successfully enabled
        """
        setup_cache_key = MFAService._email_setup_cache_key(user.id)
        cached_code = cache.get(setup_cache_key)

        # Backward-compatibility fallback for legacy rows that still used mfa_secret.
        fallback_code = user.mfa_secret

        if not cached_code and not fallback_code:
            raise ValidationError(
                "MFA not initialized", details={"mfa": "not_initialized"}
            )

        if cached_code and cached_code != code:
            raise ValidationError(
                "Invalid or expired MFA code", details={"code": "invalid_or_expired"}
            )

        if not cached_code and fallback_code != code:
            raise ValidationError("Invalid MFA code", details={"code": "invalid"})

        if cached_code:
            cache.delete(setup_cache_key)

        user.mfa_enabled = True
        user.mfa_method = "email"
        user.mfa_secret = None
        user.save(update_fields=["mfa_enabled", "mfa_method", "mfa_secret"])

        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="MFA Enabled",
            template_name="emails/mfa_enabled.html",
            context={
                "header_title": "MFA enabled",
                "first_name": user.first_name or user.email,
            },
        )

        return True

    @staticmethod
    @log_service_call
    def send_email_mfa_code(user):
        """
        Send MFA code via email for login verification.

        Args:
            user: User instance

        Returns:
            dict: Success message
        """
        code = get_random_string(6, allowed_chars="0123456789")

        cache.set(
            MFAService._email_login_cache_key(user.id),
            code,
            MFAService.EMAIL_MFA_TTL_SECONDS,
        )

        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Your TechNova Login Code",
            template_name="emails/mfa_code.html",
            context={
                "header_title": "Your Login Code",
                "first_name": user.first_name or user.email,
                "mfa_code": code,
                "code_purpose": "login",
                "expires_minutes": 5,
            },
        )

        return {
            "message": "MFA code sent to your email",
            "expires_in": MFAService.EMAIL_MFA_TTL_SECONDS,
        }

    @staticmethod
    @log_service_call
    def verify_email_mfa_code(user, code):
        """
        Verify email MFA code during login.

        Args:
            user: User instance
            code (str): MFA code from email

        Returns:
            bool: True if code is valid
        """
        login_cache_key = MFAService._email_login_cache_key(user.id)
        stored_code = cache.get(login_cache_key)

        if not stored_code or stored_code != code:
            return False

        cache.delete(login_cache_key)
        return True
