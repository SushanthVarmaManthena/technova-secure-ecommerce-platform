"""Admin configuration for core models."""

from django.contrib import admin
from .models import AuditLog


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    """Admin configuration for AuditLog model."""

    list_display = ("id", "event_type", "user", "action", "success", "timestamp")
    list_filter = ("event_type", "success", "timestamp")
    search_fields = ("user__email", "action", "resource", "ip_address")
    readonly_fields = (
        "id",
        "event_type",
        "user",
        "action",
        "resource",
        "success",
        "ip_address",
        "user_agent",
        "details",
        "timestamp",
    )

    def has_add_permission(self, request):
        """Disable manual creation of audit logs."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Disable deletion of audit logs."""
        return False

    def has_change_permission(self, request, obj=None):
        """Disable editing of audit logs."""
        return False
