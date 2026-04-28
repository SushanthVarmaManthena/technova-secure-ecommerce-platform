"""
Authentication API views for TechNova backend.

This module provides endpoints for registration, login, MFA, password rese
logout, and tologin, MFA, password management, logout, and user profile management.
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from django.conf import settings
from django.contrib.auth import get_user_model
from core.exceptions import AuthenticationError, ValidationError
from core.ratelimit import auth_ratelimit, user_ratelimit
from accounts.services import AuthService, MFAService, UserService, AddressService
from accounts.serializers import (
    UserSerializer,
    RegisterSerializer,
    AddressSerializer,
    UserProfileSerializer,
)
from accounts.models import Address

logger = logging.getLogger(__name__)

User = get_user_model()


def get_client_ip(request):
    """Extract client IP address from request."""
    x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0]
    else:
        ip = request.META.get("REMOTE_ADDR")
    return ip


def set_jwt_cookies(response, access_token, refresh_token):
    """Set JWT tokens as httpOnly cookies."""
    response.set_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE"],
        value=access_token,
        httponly=settings.SIMPLE_JWT["AUTH_COOKIE_HTTP_ONLY"],
        secure=settings.SIMPLE_JWT["AUTH_COOKIE_SECURE"],
        samesite=settings.SIMPLE_JWT["AUTH_COOKIE_SAMESITE"],
        path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
    )
    response.set_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"],
        value=refresh_token,
        httponly=settings.SIMPLE_JWT["AUTH_COOKIE_HTTP_ONLY"],
        secure=settings.SIMPLE_JWT["AUTH_COOKIE_SECURE"],
        samesite=settings.SIMPLE_JWT["AUTH_COOKIE_SAMESITE"],
        path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
    )


def clear_jwt_cookies(response):
    """Clear JWT cookies."""
    response.delete_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE"],
        path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
    )
    response.delete_cookie(
        key=settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"],
        path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
    )


class RegisterView(APIView):
    """
    User registration endpoint.

    POST /api/v1/auth/register/
    {
        "email": "user@example.com",
        "password": "securepassword",
        "first_name": "John",
        "last_name": "Doe"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Register a new user."""
        from django.contrib.auth import get_user_model

        User = get_user_model()

        email = request.data.get("email")
        password = request.data.get("password")
        first_name = request.data.get("first_name", "")
        last_name = request.data.get("last_name", "")

        if not email or not password:
            raise ValidationError(
                "Email and password are required",
                details={"fields": ["email", "password"]},
            )

        if User.objects.filter(email=email).exists():
            return Response(
                {
                    "message": "An account with this email already exists.",
                    "code": "email_already_exists",
                },
                status=status.HTTP_409_CONFLICT,
            )

        user = AuthService.register_user(email, password, first_name, last_name)

        return Response(
            {
                "message": "Registration successful. Please check your email to verify your account.",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_201_CREATED,
        )


class VerifyEmailView(APIView):
    """
    Email verification endpoint.

    POST /api/v1/auth/verify-email/
    {
        "token": "verification_token"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Verify user email with token."""
        token = request.data.get("token")

        if not token:
            raise ValidationError(
                "Verification token is required", details={"field": "token"}
            )

        user = AuthService.verify_email(token)

        return Response(
            {
                "message": "Email verified successfully",
                "user": UserSerializer(user).data,
            },
            status=status.HTTP_200_OK,
        )


class LoginView(APIView):
    """
    User login endpoint.

    POST /api/v1/auth/login/
    {
        "email": "user@example.com",
        "password": "securepassword"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Authenticate user and return JWT tokens."""
        email = request.data.get("email")
        password = request.data.get("password")

        if not email or not password:
            raise ValidationError(
                "Email and password are required",
                details={"fields": ["email", "password"]},
            )

        ip_address = get_client_ip(request)
        user_agent = request.META.get("HTTP_USER_AGENT", "")

        result = AuthService.login(email, password, ip_address, user_agent)

        # Check if MFA is required
        if result.get("requires_mfa"):
            return Response(
                {
                    "requires_mfa": True,
                    "mfa_method": result.get("mfa_method", "app"),
                    "temp_token": result["temp_token"],
                    "user_id": result["user_id"],
                    "message": "MFA verification required",
                },
                status=status.HTTP_200_OK,
            )

        # Set JWT cookies
        response = Response(
            {
                "message": "Login successful",
                "user": UserSerializer(result["user"]).data,
            },
            status=status.HTTP_200_OK,
        )

        set_jwt_cookies(response, result["access_token"], result["refresh_token"])

        return response


class VerifyMFAView(APIView):
    """
    MFA verification endpoint.

    POST /api/v1/auth/verify-mfa/
    {
        "temp_token": "temporary_token",
        "mfa_code": "123456"
    }
    """

    permission_classes = [permissions.AllowAny]

    @auth_ratelimit(rate="10/m")
    def post(self, request):
        """Verify MFA code and complete login."""
        temp_token = request.data.get("temp_token")
        mfa_code = request.data.get("mfa_code")
        mfa_method = request.data.get("method", "app")

        if not temp_token or not mfa_code:
            raise ValidationError(
                "Temporary token and MFA code are required",
                details={"fields": ["temp_token", "mfa_code"]},
            )

        result = AuthService.verify_mfa(temp_token, mfa_code, mfa_method)

        # Set JWT cookies
        response = Response(
            {
                "message": "MFA verification successful",
                "user": UserSerializer(result["user"]).data,
            },
            status=status.HTTP_200_OK,
        )

        set_jwt_cookies(response, result["access_token"], result["refresh_token"])

        return response


class PasswordResetRequestView(APIView):
    """
    Password reset request endpoint.

    POST /api/v1/auth/password-reset/
    {
        "email": "user@example.com"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Request password reset email."""
        email = request.data.get("email")

        if not email:
            raise ValidationError("Email is required", details={"field": "email"})

        AuthService.request_password_reset(email)

        # Always return success to prevent email enumeration
        return Response(
            {"message": "If the email exists, a password reset link has been sent"},
            status=status.HTTP_200_OK,
        )


class PasswordResetConfirmView(APIView):
    """
    Password reset confirmation endpoint.

    POST /api/v1/auth/password-reset-confirm/
    {
        "token": "reset_token",
        "new_password": "newsecurepassword"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Reset password with token."""
        token = request.data.get("token")
        new_password = request.data.get("new_password")

        if not token or not new_password:
            raise ValidationError(
                "Token and new password are required",
                details={"fields": ["token", "new_password"]},
            )

        user = AuthService.reset_password(token, new_password)

        return Response(
            {"message": "Password reset successful"}, status=status.HTTP_200_OK
        )


class LogoutView(APIView):
    """
    User logout endpoint.

    POST /api/v1/auth/logout/
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Logout user and blacklist refresh token."""
        # Get refresh token from cookies or request body
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"])
        if not refresh_token:
            refresh_token = request.data.get("refresh_token")

        if refresh_token and request.user.is_authenticated:
            AuthService.logout(request.user, refresh_token)

        # Clear cookies
        response = Response({"message": "Logout successful"}, status=status.HTTP_200_OK)

        clear_jwt_cookies(response)

        return response


class EnableMFAView(APIView):
    """
    Enable MFA for user.

    POST /api/v1/auth/mfa/enable/
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Enable MFA and return QR code."""
        result = MFAService.enable_mfa(request.user)

        return Response(
            {
                "message": "MFA setup initiated. Scan the QR code with your authenticator app.",
                "qr_code": result["qr_code"],
                "secret": result["secret"],
                "backup_codes": result["backup_codes"],
            },
            status=status.HTTP_200_OK,
        )


class ConfirmMFAView(APIView):
    """
    Confirm MFA setup with verification code.

    POST /api/v1/auth/mfa/confirm/
    {
        "code": "123456"
    }
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Verify MFA code and enable MFA."""
        code = request.data.get("code")

        if not code:
            raise ValidationError("MFA code is required", details={"field": "code"})

        MFAService.verify_and_enable_mfa(request.user, code)

        return Response(
            {"message": "MFA enabled successfully"}, status=status.HTTP_200_OK
        )


class DisableMFAView(APIView):
    """
    Disable MFA for user.

    POST /api/v1/auth/mfa/disable/
    {
        "password": "userpassword"
    }
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Disable MFA after password verification."""
        password = request.data.get("password")

        if not password:
            raise ValidationError("Password is required", details={"field": "password"})

        MFAService.disable_mfa(request.user, password)

        return Response(
            {"message": "MFA disabled successfully"}, status=status.HTTP_200_OK
        )


class RegenerateBackupCodesView(APIView):
    """
    Regenerate MFA backup codes.

    POST /api/v1/auth/mfa/backup-codes/regenerate/
    {
        "password": "userpassword"
    }
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Regenerate backup codes after password verification."""
        password = request.data.get("password")

        if not password:
            raise ValidationError("Password is required", details={"field": "password"})

        backup_codes = MFAService.regenerate_backup_codes(request.user, password)

        return Response(
            {
                "message": "Backup codes regenerated successfully",
                "backup_codes": backup_codes,
            },
            status=status.HTTP_200_OK,
        )


class EnableEmailMFAView(APIView):
    """
    Enable MFA via email (OTP sent to email).

    POST /api/v1/auth/mfa/email/enable/
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Send MFA code to user's email."""
        result = MFAService.enable_email_mfa(request.user)

        return Response(
            {
                "message": result["message"],
                "method": result["method"],
                "expires_in": result.get("expires_in"),
            },
            status=status.HTTP_200_OK,
        )


class ConfirmEmailMFAView(APIView):
    """
    Confirm email MFA setup with verification code.

    POST /api/v1/auth/mfa/email/confirm/
    {
        "code": "123456"
    }
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        """Verify email MFA code and enable MFA."""
        code = request.data.get("code")

        if not code:
            raise ValidationError("MFA code is required", details={"field": "code"})

        MFAService.verify_and_enable_email_mfa(request.user, code)

        return Response(
            {"message": "MFA enabled successfully"}, status=status.HTTP_200_OK
        )


class SendEmailMFAView(APIView):
    """
    Send MFA code via email for login verification.

    POST /api/v1/auth/mfa/email/send/
    """

    permission_classes = [permissions.AllowAny]

    @auth_ratelimit(rate="5/m")
    def post(self, request):
        """Send MFA code to user's email for login."""
        temp_token = request.data.get("temp_token")
        user_id = request.data.get("user_id")

        if not temp_token or not user_id:
            raise ValidationError(
                "Temporary token and user ID are required",
                details={"fields": ["temp_token", "user_id"]},
            )

        from django.core.cache import cache

        cached_user_id = cache.get(f"mfa_pending:{temp_token}")

        if not cached_user_id or cached_user_id != user_id:
            raise ValidationError(
                "Invalid or expired MFA session", details={"temp_token": "invalid"}
            )

        try:
            from django.contrib.auth import get_user_model

            User = get_user_model()
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            raise ValidationError(
                "Invalid or expired session", details={"session": "invalid"}
            )

        result = MFAService.send_email_mfa_code(user)

        return Response(result, status=status.HTTP_200_OK)


class RefreshTokenView(APIView):
    """
    Refresh JWT access token using refresh token from cookie.

    POST /api/v1/auth/token/refresh/
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Refresh access token using refresh token from cookie."""
        # Get refresh token from cookie
        refresh_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE_REFRESH"])

        if not refresh_token:
            return Response(
                {
                    "error": {
                        "code": "AUTHENTICATION_ERROR",
                        "message": "Refresh token not found",
                        "details": {"error": "No refresh token in cookies"},
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )

        try:
            # Validate and decode refresh token
            refresh = RefreshToken(refresh_token)

            # Get new access token
            access_token = str(refresh.access_token)

            # Set new access token in cookie
            response = Response(
                {"message": "Token refreshed successfully"}, status=status.HTTP_200_OK
            )

            response.set_cookie(
                key=settings.SIMPLE_JWT["AUTH_COOKIE"],
                value=access_token,
                httponly=settings.SIMPLE_JWT["AUTH_COOKIE_HTTP_ONLY"],
                secure=settings.SIMPLE_JWT["AUTH_COOKIE_SECURE"],
                samesite=settings.SIMPLE_JWT["AUTH_COOKIE_SAMESITE"],
                path=settings.SIMPLE_JWT["AUTH_COOKIE_PATH"],
            )

            return response

        except Exception as e:
            return Response(
                {
                    "error": {
                        "code": "AUTHENTICATION_ERROR",
                        "message": "Invalid or expired refresh token",
                        "details": {"error": str(e)},
                    }
                },
                status=status.HTTP_401_UNAUTHORIZED,
            )


class WebSocketTokenView(APIView):
    """
    Get JWT token for WebSocket authentication.

    This endpoint returns the JWT access token so it can be used
    in WebSocket connections via query string parameter.

    GET /api/v1/auth/ws-token/
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        """
        Return the access token for WebSocket authentication.

        The token is returned in the response body (not httpOnly cookie)
        so the frontend JavaScript can read it and pass it to the
        WebSocket connection.
        """
        # Generate a fresh access token for the authenticated user
        access_token = AccessToken.for_user(request.user)

        return Response({"token": str(access_token)}, status=status.HTTP_200_OK)


class VerifyRiskCodeView(APIView):
    """
    Verify risk assessment code for high-risk login.

    POST /api/v1/auth/verify-risk/
    {
        "user_id": "uuid",
        "code": "123456"
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Verify risk code and complete login."""
        user_id = request.data.get("user_id")
        code = request.data.get("code")

        if not user_id or not code:
            raise ValidationError(
                "User ID and verification code are required",
                details={"fields": ["user_id", "code"]},
            )

        result = AuthService.verify_risk_code(user_id, code)

        # Set JWT cookies
        response = Response(
            {
                "message": "Verification successful",
                "user": UserSerializer(result["user"]).data,
            },
            status=status.HTTP_200_OK,
        )

        set_jwt_cookies(response, result["access_token"], result["refresh_token"])

        return response


class UserDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update the authenticated user's profile.

    GET  /api/v1/accounts/me/
    PUT  /api/v1/accounts/me/
    PATCH /api/v1/accounts/me/
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return UserService.get_user_by_id(self.request.user.id)

    def perform_update(self, serializer):
        UserService.update_profile(self.request.user, serializer.validated_data)
        logger.info(f"User profile updated: {self.request.user.email}")


class AdminUserCreateView(generics.CreateAPIView):
    """
    Admin-only endpoint to create new user accounts.

    POST /api/v1/accounts/admin/users/create/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        vd = serializer.validated_data
        user = AuthService.register_user(
            email=vd["email"],
            password=vd["password"],
            first_name=vd.get("first_name", ""),
            last_name=vd.get("last_name", ""),
        )
        logger.info(f"Admin created new user: {user.email}")
        headers = self.get_success_headers(UserSerializer(user).data)
        return Response(
            UserSerializer(user).data, status=status.HTTP_201_CREATED, headers=headers
        )


# ── Admin User Management Views ───────────────────────────────────────────────


class AdminUserListView(generics.ListAPIView):
    """
    Admin endpoint to list and filter all users.

    GET /api/v1/accounts/admin/users/
    Query params: is_active, is_verified, is_staff, search, role
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        filters = {
            k: v
            for k, v in {
                "is_active": self.request.query_params.get("is_active"),
                "is_verified": self.request.query_params.get("is_verified"),
                "is_staff": self.request.query_params.get("is_staff"),
                "search": self.request.query_params.get("search"),
                "role": self.request.query_params.get("role"),
            }.items()
            if v is not None
        }
        # Convert string booleans
        for key in ("is_active", "is_verified", "is_staff"):
            if key in filters:
                filters[key] = filters[key].lower() == "true"
        return UserService.get_all_users(filters)


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """
    Admin endpoint to retrieve or update any user.

    GET/PUT/PATCH /api/v1/accounts/admin/users/<uuid:pk>/
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_object(self):
        return UserService.get_user_by_id(self.kwargs["pk"])

    def perform_update(self, serializer):
        UserService.update_profile(self.get_object(), serializer.validated_data)


class AdminUserActivateView(APIView):
    """
    Activate a user account.

    POST /api/v1/accounts/admin/users/<uuid:pk>/activate/
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        user = UserService.activate_user(pk)
        return Response(
            {"message": f"User {user.email} activated."}, status=status.HTTP_200_OK
        )


class AdminUserDeactivateView(APIView):
    """
    Deactivate a user account.

    POST /api/v1/accounts/admin/users/<uuid:pk>/deactivate/
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        user = UserService.deactivate_user(pk)
        return Response(
            {"message": f"User {user.email} deactivated."}, status=status.HTTP_200_OK
        )


class AdminUserUnlockView(APIView):
    """
    Unlock a locked user account.

    POST /api/v1/accounts/admin/users/<uuid:pk>/unlock/
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        UserService.unlock_account(pk)
        return Response({"message": "Account unlocked."}, status=status.HTTP_200_OK)


class AdminUserRoleView(APIView):
    """
    Assign or remove a role from a user.

    POST /api/v1/accounts/admin/users/<uuid:pk>/roles/
    Body: {"role": "staff", "action": "assign"|"remove"}
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        role = request.data.get("role")
        action = request.data.get("action", "assign")

        if not role:
            raise ValidationError("role is required")

        if action == "assign":
            UserService.assign_role(pk, role, assigned_by=request.user)
            return Response(
                {"message": f'Role "{role}" assigned.'}, status=status.HTTP_200_OK
            )
        elif action == "remove":
            UserService.remove_role(pk, role, removed_by=request.user)
            return Response(
                {"message": f'Role "{role}" removed.'}, status=status.HTTP_200_OK
            )
        else:
            raise ValidationError('action must be "assign" or "remove"')


class AdminUserStaffView(APIView):
    """
    Grant or revoke Django admin (staff) access.

    POST /api/v1/accounts/admin/users/<uuid:pk>/staff/
    Body: {"is_staff": true|false}
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        is_staff = request.data.get("is_staff")
        if is_staff is None:
            raise ValidationError("is_staff is required")
        user = UserService.set_staff_status(pk, bool(is_staff))
        action = "granted" if is_staff else "revoked"
        return Response(
            {"message": f"Staff access {action} for {user.email}."},
            status=status.HTTP_200_OK,
        )


class AdminUserStatsView(APIView):
    """
    User statistics for admin dashboard.

    GET /api/v1/accounts/admin/stats/
    """

    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        return Response(UserService.get_user_stats(), status=status.HTTP_200_OK)


class AdminBulkUserActionView(APIView):
    """
    Bulk activate or deactivate users.

    POST /api/v1/accounts/admin/users/bulk/
    Body: {"user_ids": ["uuid1", "uuid2"], "action": "activate"|"deactivate"}
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        user_ids = request.data.get("user_ids", [])
        action = request.data.get("action")

        if not user_ids:
            raise ValidationError("user_ids is required")
        if action not in ("activate", "deactivate"):
            raise ValidationError('action must be "activate" or "deactivate"')

        if action == "activate":
            count = UserService.bulk_activate(user_ids)
        else:
            count = UserService.bulk_deactivate(user_ids)

        return Response(
            {"message": f"{count} users {action}d."}, status=status.HTTP_200_OK
        )


# ── Address Views ─────────────────────────────────────────────────────────────


class AddressListCreateView(generics.ListCreateAPIView):
    """
    List and create addresses for the authenticated user.

    GET  /api/v1/accounts/addresses/
    POST /api/v1/accounts/addresses/
    """

    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return AddressService.get_addresses(self.request.user)

    def perform_create(self, serializer):
        address = AddressService.create_address(
            self.request.user, serializer.validated_data
        )
        serializer.instance = address


class AddressDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Retrieve, update, or delete a specific address.

    GET    /api/v1/accounts/addresses/<uuid>/
    PATCH  /api/v1/accounts/addresses/<uuid>/
    DELETE /api/v1/accounts/addresses/<uuid>/
    """

    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return AddressService.get_address(self.request.user, self.kwargs["pk"])

    def perform_update(self, serializer):
        address = AddressService.update_address(
            self.request.user, self.kwargs["pk"], serializer.validated_data
        )
        serializer.instance = address

    def perform_destroy(self, instance):
        AddressService.delete_address(self.request.user, instance.pk)


class AddressSetDefaultView(APIView):
    """
    Set an address as the default.

    POST /api/v1/accounts/addresses/<uuid>/set-default/
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        address = AddressService.set_default(request.user, pk)
        return Response(AddressSerializer(address).data)


class ChangePasswordView(APIView):
    """
    Change password for the authenticated user.

    POST /api/v1/accounts/change-password/
    { "current_password": "...", "new_password": "..." }
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        current_password = request.data.get("current_password")
        new_password = request.data.get("new_password")

        if not current_password or not new_password:
            raise ValidationError(
                "current_password and new_password are required",
                details={"fields": ["current_password", "new_password"]},
            )

        UserService.change_password(request.user, current_password, new_password)
        return Response(
            {"message": "Password changed successfully"}, status=status.HTTP_200_OK
        )


class UserProfileView(APIView):
    """
    Retrieve and update the authenticated user's extended profile.

    GET   /api/v1/accounts/profile/
    PATCH /api/v1/accounts/profile/
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        profile = UserService.get_or_create_profile(request.user)
        return Response(UserProfileSerializer(profile).data)

    def patch(self, request):
        profile = UserService.update_user_profile(request.user, request.data)
        return Response(UserProfileSerializer(profile).data)
