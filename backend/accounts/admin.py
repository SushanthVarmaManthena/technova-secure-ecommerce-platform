"""
Django admin configuration for accounts app.
"""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    User,
    UserSecurityProfile,
    UserDevice,
    MFABackupCode,
    Role,
    Permission,
    RolePermission,
    UserRole,
)


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    """Admin configuration for User model."""

    list_display = (
        "email",
        "first_name",
        "last_name",
        "is_verified",
        "mfa_enabled",
        "is_active",
        "date_joined",
    )
    list_filter = (
        "is_active",
        "is_staff",
        "is_verified",
        "mfa_enabled",
        "is_superuser",
    )
    search_fields = ("email", "first_name", "last_name")
    ordering = ("-date_joined",)

    fieldsets = (
        (None, {"fields": ("email", "password")}),
        (
            "Personal Info",
            {
                "fields": (
                    "first_name",
                    "last_name",
                    "phone_number",
                    "image",
                    "banner_image",
                )
            },
        ),
        ("Security", {"fields": ("mfa_enabled", "mfa_secret", "is_verified")}),
        (
            "Permissions",
            {
                "fields": (
                    "is_active",
                    "is_staff",
                    "is_superuser",
                    "groups",
                    "user_permissions",
                )
            },
        ),
        ("Important Dates", {"fields": ("last_login", "date_joined")}),
    )

    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": (
                    "email",
                    "password1",
                    "password2",
                    "first_name",
                    "last_name",
                ),
            },
        ),
    )


@admin.register(UserSecurityProfile)
class UserSecurityProfileAdmin(admin.ModelAdmin):
    """Admin configuration for UserSecurityProfile model."""

    list_display = (
        "user",
        "failed_login_attempts",
        "locked_until",
        "last_password_change",
        "is_locked",
    )
    list_filter = ("locked_until",)
    search_fields = ("user__email",)
    raw_id_fields = ("user",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(UserDevice)
class UserDeviceAdmin(admin.ModelAdmin):
    """Admin configuration for UserDevice model."""

    list_display = (
        "user",
        "device_name",
        "device_hash",
        "is_trusted",
        "first_seen",
        "last_seen",
    )
    list_filter = ("is_trusted",)
    search_fields = ("user__email", "device_name", "user_agent")
    raw_id_fields = ("user",)
    readonly_fields = ("first_seen", "last_seen")


@admin.register(MFABackupCode)
class MFABackupCodeAdmin(admin.ModelAdmin):
    """Admin configuration for MFABackupCode model."""

    list_display = ("user", "is_used", "used_at", "created_at")
    list_filter = ("is_used",)
    search_fields = ("user__email",)
    raw_id_fields = ("user",)
    readonly_fields = ("created_at",)


@admin.register(Role)
class RoleAdmin(admin.ModelAdmin):
    """Admin configuration for Role model."""

    list_display = ("name", "description", "created_at")
    list_filter = ("name",)
    search_fields = ("name", "description")


@admin.register(Permission)
class PermissionAdmin(admin.ModelAdmin):
    """Admin configuration for Permission model."""

    list_display = ("name", "codename", "resource", "action", "created_at")
    list_filter = ("resource", "action")
    search_fields = ("name", "codename", "resource")


@admin.register(RolePermission)
class RolePermissionAdmin(admin.ModelAdmin):
    """Admin configuration for RolePermission model."""

    list_display = ("role", "permission", "created_at")
    list_filter = ("role",)
    search_fields = ("role__name", "permission__name")
    raw_id_fields = ("role", "permission")


@admin.register(UserRole)
class UserRoleAdmin(admin.ModelAdmin):
    """Admin configuration for UserRole model."""

    list_display = ("user", "role", "assigned_by", "assigned_at")
    list_filter = ("role",)
    search_fields = ("user__email", "role__name")
    raw_id_fields = ("user", "role", "assigned_by")
    readonly_fields = ("assigned_at",)
