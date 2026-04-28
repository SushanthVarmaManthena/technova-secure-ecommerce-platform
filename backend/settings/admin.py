"""Admin configuration for settings app."""

from django.contrib import admin
from .models import SeoSetting, HeaderSetting


@admin.register(SeoSetting)
class SeoSettingAdmin(admin.ModelAdmin):
    """Admin configuration for SeoSetting model."""

    list_display = ("site_name", "site_title", "email", "phone", "updated_at")
    search_fields = ("site_name", "site_title", "email")
    readonly_fields = ("id", "created_at", "updated_at")
    raw_id_fields = ("meta_image", "favicon")

    fieldsets = (
        ("Site Identity", {"fields": ("id", "site_name", "site_title")}),
        (
            "SEO",
            {"fields": ("metadescription", "meta_keywords", "meta_image", "favicon")},
        ),
        ("Contact Info", {"fields": ("email", "phone", "address")}),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(HeaderSetting)
class HeaderSettingAdmin(admin.ModelAdmin):
    """Admin configuration for HeaderSetting model."""

    list_display = ("id", "header_logo", "email_logo", "footer_logo", "updated_at")
    readonly_fields = ("id", "created_at", "updated_at")
    raw_id_fields = ("header_logo", "email_logo", "footer_logo")

    fieldsets = (
        ("Logos", {"fields": ("id", "header_logo", "email_logo", "footer_logo")}),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )
