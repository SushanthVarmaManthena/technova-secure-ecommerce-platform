from django.contrib import admin
from .models import Notification, NotificationPreference, NotificationTemplate


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    """Admin interface for Notification model."""

    list_display = [
        "id",
        "user",
        "title",
        "notification_type",
        "channel",
        "is_read",
        "created_at",
    ]
    list_filter = ["notification_type", "channel", "is_read", "created_at"]
    search_fields = ["user__email", "title", "message"]
    readonly_fields = ["id", "created_at", "read_at"]
    date_hierarchy = "created_at"

    fieldsets = (
        ("Basic Information", {"fields": ("id", "user", "title", "message")}),
        ("Classification", {"fields": ("notification_type", "channel")}),
        ("Status", {"fields": ("is_read", "read_at", "created_at")}),
    )


@admin.register(NotificationPreference)
class NotificationPreferenceAdmin(admin.ModelAdmin):
    """Admin interface for NotificationPreference model."""

    list_display = [
        "user",
        "notification_type",
        "websocket_enabled",
        "email_enabled",
        "sms_enabled",
        "batch_enabled",
    ]
    list_filter = [
        "notification_type",
        "websocket_enabled",
        "email_enabled",
        "sms_enabled",
        "batch_enabled",
    ]
    search_fields = ["user__email"]

    fieldsets = (
        ("User", {"fields": ("user", "notification_type")}),
        ("Channels", {"fields": ("websocket_enabled", "email_enabled", "sms_enabled")}),
        ("Batching", {"fields": ("batch_enabled", "batch_frequency")}),
    )


@admin.register(NotificationTemplate)
class NotificationTemplateAdmin(admin.ModelAdmin):
    """Admin interface for NotificationTemplate model."""

    list_display = [
        "name",
        "notification_type",
        "is_active",
        "created_at",
        "updated_at",
    ]
    list_filter = ["notification_type", "is_active", "created_at"]
    search_fields = ["name", "title_template", "message_template"]
    readonly_fields = ["id", "created_at", "updated_at"]

    fieldsets = (
        (
            "Basic Information",
            {"fields": ("id", "name", "notification_type", "is_active")},
        ),
        ("Templates", {"fields": ("title_template", "message_template", "variables")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )
