"""
Authentication service for TechNova backend.

This module provides authentication operations including registration,
login, password management, and email verification.
"""

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.utils.crypto import get_random_string
from django.contrib.auth.hashers import make_password, check_password
from django.conf import settings
from rest_framework_simplejwt.tokens import RefreshToken
from core.exceptions import AuthenticationError, ValidationError
from core.logging import log_service_call, AuditLogger
from core.encryption import encryption_service
from accounts.models import UserSecurityProfile
import logging

logger = logging.getLogger(__name__)

User = get_user_model()


class AuthService:
    """Service for authentication operations."""

    @staticmethod
    def _resolve_mfa_method(user):
        """
        Resolve the effective MFA method for a user.

        Backward-compatibility:
        - Older email-MFA enrollments may still have mfa_method='app' but no mfa_secret.
          In that case, normalize to 'email' and persist it.
        """
        method = (user.mfa_method or "app").lower()
        if method not in {"app", "email"}:
            method = "app"

        if method == "app" and not user.mfa_secret:
            method = "email"
            if user.mfa_method != "email":
                user.mfa_method = "email"
                user.save(update_fields=["mfa_method"])

        return method

    @staticmethod
    @log_service_call
    def register_user(email, password, first_name, last_name):
        """
        Register a new user account.

        Args:
            email (str): User email address
            password (str): User password
            first_name (str): User first name
            last_name (str): User last name

        Returns:
            User: Created user instance

        Raises:
            ValidationError: If email already exists or password is weak
        """
        # Check if email already exists
        if User.objects.filter(email=email).exists():
            raise ValidationError(
                "Email already registered", details={"field": "email", "value": email}
            )

        # Validate password strength
        if len(password) < 8:
            raise ValidationError(
                "Password must be at least 8 characters", details={"field": "password"}
            )

        # Create user
        user = User.objects.create_user(
            email=email,
            password=password,
            first_name=first_name,
            last_name=last_name,
            is_verified=False,
        )

        # Create security profile
        UserSecurityProfile.objects.create(user=user)

        # Generate verification token
        verification_token = get_random_string(32)
        cache.set(f"verify:{verification_token}", str(user.id), 86400)  # 24h expiry

        frontend_url = getattr(settings, "FRONTEND_URL", "") or "http://localhost:3000"
        verification_url = (
            f"{frontend_url.rstrip('/')}/verify-email?token={verification_token}"
        )

        # Send verification email (will be implemented in email service)
        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Verify your email address",
            template_name="emails/verify_email.html",
            context={
                "header_title": "Verify your email",
                "first_name": user.first_name or user.email,
                "verification_url": verification_url,
            },
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Welcome to TechNova",
                message="Your account has been created. Please verify your email to get started.",
                notification_type="account",
            )
        except Exception as e:
            logger.warning(f"Could not send welcome notification: {e}")

        return user

    @staticmethod
    @log_service_call
    def verify_email(token):
        """
        Verify user email with token.

        Args:
            token (str): Verification token

        Returns:
            User: Verified user instance

        Raises:
            ValidationError: If token is invalid or expired
        """
        user_id = cache.get(f"verify:{token}")
        if not user_id:
            raise ValidationError(
                "Invalid or expired verification token", details={"token": "invalid"}
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValidationError(
                "Invalid verification token", details={"token": "invalid"}
            )

        user.is_verified = True
        user.save(update_fields=["is_verified"])

        cache.delete(f"verify:{token}")

        # Send welcome email
        frontend_url = getattr(settings, "FRONTEND_URL", "") or "http://localhost:3000"
        dashboard_url = f"{frontend_url.rstrip('/')}/account"

        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Welcome to TechNova!",
            template_name="emails/welcome_email.html",
            context={
                "header_title": "Welcome to TechNova!",
                "first_name": user.first_name or user.email,
                "dashboard_url": dashboard_url,
            },
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Email Verified",
                message="Your email address has been verified successfully.",
                notification_type="account",
            )
        except Exception as e:
            logger.warning(f"Could not send email verified notification: {e}")

        return user

    @staticmethod
    @log_service_call
    def login(email, password, ip_address, user_agent):
        """
        Authenticate user and return tokens.

        Args:
            email (str): User email
            password (str): User password
            ip_address (str): Request IP address
            user_agent (str): Request user agent

        Returns:
            dict: Authentication result with tokens or MFA requirement

        Raises:
            AuthenticationError: If credentials are invalid or account is locked
        """
        # Get user
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            AuditLogger.log_auth_event(
                None,
                "login_failed",
                False,
                ip_address,
                {"reason": "user_not_found", "email": email},
            )
            raise AuthenticationError("Invalid credentials")

        # Get or create security profile
        security_profile, _ = UserSecurityProfile.objects.get_or_create(user=user)

        # Check if account is locked
        if security_profile.is_locked():
            AuditLogger.log_auth_event(
                user, "login_failed", False, ip_address, {"reason": "account_locked"}
            )
            raise AuthenticationError(
                "Account is temporarily locked due to too many failed login attempts",
                details={"locked_until": security_profile.locked_until.isoformat()},
            )

        # Verify password
        if not user.check_password(password):
            security_profile.increment_failed_attempts()
            AuditLogger.log_auth_event(
                user, "login_failed", False, ip_address, {"reason": "invalid_password"}
            )
            raise AuthenticationError("Invalid credentials")

        # Check if email is verified
        if not user.is_verified:
            raise AuthenticationError(
                "Email not verified", details={"requires_verification": True}
            )

        # Reset failed attempts on successful password verification
        security_profile.reset_failed_attempts()

        # Perform risk assessment
        from .risk_assessment_service import RiskAssessmentService

        risk_score = RiskAssessmentService.calculate_risk(user, ip_address, user_agent)

        if risk_score > 0.7:
            # Require additional verification for high-risk login
            verification_code = RiskAssessmentService.send_verification_code(
                user, ip_address
            )

            AuditLogger.log_auth_event(
                user,
                "login_high_risk",
                True,
                ip_address,
                {"risk_score": risk_score, "verification_required": True},
            )

            return {
                "requires_verification": True,
                "user_id": str(user.id),
                "message": "Additional verification required due to unusual activity",
            }

        # Check if MFA is enabled
        if user.mfa_enabled:
            mfa_method = AuthService._resolve_mfa_method(user)

            # Return temporary token requiring MFA
            temp_token = get_random_string(32)
            cache.set(f"mfa_pending:{temp_token}", str(user.id), 300)  # 5 min expiry

            AuditLogger.log_auth_event(user, "login_mfa_required", True, ip_address)

            # Include MFA method info
            return {
                "requires_mfa": True,
                "mfa_method": mfa_method,
                "temp_token": temp_token,
                "user_id": str(user.id),
            }

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        AuditLogger.log_auth_event(user, "login_success", True, ip_address)

        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user": user,
        }

    @staticmethod
    @log_service_call
    def verify_mfa(temp_token, mfa_code, method=None):
        """
        Verify MFA code and complete login.

        Args:
            temp_token (str): Temporary MFA session token
            mfa_code (str): MFA code from authenticator or email
            method (str): MFA method ('app' or 'email')

        Returns:
            dict: JWT tokens and user

        Raises:
            AuthenticationError: If MFA verification fails
        """
        user_id = cache.get(f"mfa_pending:{temp_token}")
        if not user_id:
            raise AuthenticationError(
                "Invalid or expired MFA session", details={"temp_token": "invalid"}
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise AuthenticationError(
                "Invalid or expired MFA session", details={"session": "invalid"}
            )

        # Determine MFA method
        resolved_method = AuthService._resolve_mfa_method(user)
        mfa_method = (method or resolved_method or "app").lower()

        if mfa_method == "email":
            # Verify email MFA code
            from accounts.services.mfa_service import MFAService

            if not MFAService.verify_email_mfa_code(user, mfa_code):
                raise AuthenticationError(
                    "Invalid or expired MFA code",
                    details={"mfa_code": "invalid_or_expired"},
                )
        else:
            # Verify TOTP code
            import pyotp
            from core.encryption import encryption_service

            # Decrypt the stored secret
            try:
                decrypted_secret = encryption_service.decrypt(user.mfa_secret)
            except Exception:
                raise AuthenticationError(
                    "MFA secret is corrupted", details={"mfa": "corrupted"}
                )

            totp = pyotp.TOTP(decrypted_secret)

            if not totp.verify(mfa_code, valid_window=1):
                # Check backup codes
                from accounts.models import MFABackupCode

                backup_codes = MFABackupCode.objects.filter(user=user, is_used=False)

                code_valid = False
                for backup_code in backup_codes:
                    if check_password(mfa_code, backup_code.code_hash):
                        backup_code.mark_as_used()
                        code_valid = True

                        # Auto-regenerate if running low on backup codes
                        remaining = MFABackupCode.objects.filter(
                            user=user, is_used=False
                        ).count()
                        if remaining <= 2:
                            from accounts.services.mfa_service import MFAService

                            MFAService.regenerate_backup_codes(
                                user, skip_password_check=True
                            )

                        break

                if not code_valid:
                    raise AuthenticationError(
                        "Invalid MFA code", details={"mfa_code": "invalid"}
                    )

        cache.delete(f"mfa_pending:{temp_token}")

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user": user,
        }

    @staticmethod
    @log_service_call
    def request_password_reset(email):
        """
        Send password reset email.

        Args:
            email (str): User email address

        Note:
            Does not reveal if email exists for security reasons
        """
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Don't reveal if email exists
            return

        # Generate reset token
        reset_token = get_random_string(32)
        cache.set(f"reset:{reset_token}", str(user.id), 3600)  # 1 hour expiry

        # Send reset email
        from mailing.services import EmailService

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Password Reset Request",
            template_name="emails/password_reset.html",
            context={
                "header_title": "Reset your password",
                "first_name": user.first_name or user.email,
                "reset_token": reset_token,
            },
        )

    @staticmethod
    @log_service_call
    def reset_password(token, new_password):
        """
        Reset user password with token.

        Args:
            token (str): Password reset token
            new_password (str): New password

        Returns:
            User: User with updated password

        Raises:
            ValidationError: If token is invalid or password is weak
        """
        user_id = cache.get(f"reset:{token}")
        if not user_id:
            raise ValidationError(
                "Invalid or expired reset token", details={"token": "invalid"}
            )

        # Validate password strength
        if len(new_password) < 8:
            raise ValidationError(
                "Password must be at least 8 characters", details={"field": "password"}
            )

        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValidationError(
                "Invalid or expired reset token", details={"token": "invalid"}
            )

        user.set_password(new_password)
        user.save()

        # Update security profile
        security_profile, _ = UserSecurityProfile.objects.get_or_create(user=user)
        from django.utils import timezone

        security_profile.last_password_change = timezone.now()
        security_profile.save(update_fields=["last_password_change"])

        cache.delete(f"reset:{token}")

        # Send confirmation email
        from mailing.services import EmailService

        dashboard_url = (
            f"{EmailService._get_protocol()}://{EmailService._get_domain()}/dashboard"
        )

        EmailService.send_transactional_email(
            recipient=user.email,
            subject="Password Changed",
            template_name="emails/password_changed.html",
            context={
                "header_title": "Password changed",
                "first_name": user.first_name or user.email,
                "dashboard_url": dashboard_url,
            },
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Password Changed",
                message="Your password has been changed successfully. If you did not do this, contact support immediately.",
                notification_type="account",
            )
        except Exception as e:
            logger.warning(f"Could not send password changed notification: {e}")

        return user

    @staticmethod
    @log_service_call
    def logout(user, refresh_token):
        """
        Logout user and blacklist refresh token.

        Args:
            user: User instance
            refresh_token (str): Refresh token to blacklist

        Returns:
            dict: Success message
        """
        try:
            token = RefreshToken(refresh_token)
            token.blacklist()
        except Exception as e:
            # Token might already be blacklisted or invalid
            pass

        AuditLogger.log_auth_event(
            user, "logout", True, "unknown", {"method": "manual"}
        )

        return {"message": "Logged out successfully"}

    @staticmethod
    @log_service_call
    def verify_risk_code(user_id, code):
        """
        Verify risk assessment verification code.

        Args:
            user_id (str): User ID
            code (str): Verification code

        Returns:
            dict: JWT tokens and user

        Raises:
            AuthenticationError: If verification fails
        """
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise AuthenticationError(
                "Invalid or expired verification session",
                details={"session": "invalid"},
            )

        from .risk_assessment_service import RiskAssessmentService

        if not RiskAssessmentService.verify_code(user, code):
            raise AuthenticationError(
                "Invalid or expired verification code", details={"code": "invalid"}
            )

        # Generate JWT tokens
        refresh = RefreshToken.for_user(user)

        AuditLogger.log_auth_event(user, "risk_verification_success", True, "unknown")

        return {
            "access_token": str(refresh.access_token),
            "refresh_token": str(refresh),
            "user": user,
        }
