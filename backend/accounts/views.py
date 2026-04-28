"""
Account API views for TechNova backend.

This module provides endpoints for user profile management, address CRUD,
password change, extended profile, and admin user management.

Authentication endpoints (login, register, MFA, etc.) live in auth_views.py.
"""

import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, permissions, generics
from django.contrib.auth import get_user_model
from core.exceptions import ValidationError
from accounts.services import AuthService, UserService, AddressService
from accounts.serializers import (
    UserSerializer,
    RegisterSerializer,
    AddressSerializer,
    UserProfileSerializer,
)

logger = logging.getLogger(__name__)

User = get_user_model()


# ── User Profile ──────────────────────────────────────────────────────────────


class UserDetailView(generics.RetrieveUpdateAPIView):
    """
    Retrieve and update the authenticated user's core profile.

    GET   /api/v1/accounts/me/
    PATCH /api/v1/accounts/me/
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return UserService.get_user_by_id(self.request.user.id)

    def perform_update(self, serializer):
        UserService.update_profile(self.request.user, serializer.validated_data)
        logger.info(f"User profile updated: {self.request.user.email}")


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


# ── Addresses ─────────────────────────────────────────────────────────────────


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
            self.request.user, dict(serializer.validated_data)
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
            self.request.user, self.kwargs["pk"], dict(serializer.validated_data)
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


# ── Admin User Management ─────────────────────────────────────────────────────


class AdminUserCreateView(generics.CreateAPIView):
    """
    Admin-only endpoint to create new user accounts.

    POST /api/v1/accounts/admin/users/create/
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
        for key in ("is_active", "is_verified", "is_staff"):
            if key in filters:
                filters[key] = filters[key].lower() == "true"
        return UserService.get_all_users(filters)


class AdminUserDetailView(generics.RetrieveUpdateAPIView):
    """
    Admin endpoint to retrieve or update any user.

    GET/PATCH /api/v1/accounts/admin/users/<uuid:pk>/
    """

    serializer_class = UserSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_object(self):
        return UserService.get_user_by_id(self.kwargs["pk"])

    def perform_update(self, serializer):
        UserService.update_profile(self.get_object(), serializer.validated_data)


class AdminUserActivateView(APIView):
    """POST /api/v1/accounts/admin/users/<uuid:pk>/activate/"""

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        user = UserService.activate_user(pk)
        return Response(
            {"message": f"User {user.email} activated."}, status=status.HTTP_200_OK
        )


class AdminUserDeactivateView(APIView):
    """POST /api/v1/accounts/admin/users/<uuid:pk>/deactivate/"""

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        user = UserService.deactivate_user(pk)
        return Response(
            {"message": f"User {user.email} deactivated."}, status=status.HTTP_200_OK
        )


class AdminUserUnlockView(APIView):
    """POST /api/v1/accounts/admin/users/<uuid:pk>/unlock/"""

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
    """GET /api/v1/accounts/admin/stats/"""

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
