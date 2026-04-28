"""
Django admin configuration for media_library app.
"""

from django.contrib import admin
from .models import MediaFile, MediaImage


@admin.register(MediaFile)
class MediaFileAdmin(admin.ModelAdmin):
    """Admin configuration for MediaFile model."""

    list_display = ("title", "file", "content_type", "size", "created_at")
    list_filter = ("content_type",)
    search_fields = ("title", "description")
    readonly_fields = ("created_at", "updated_at", "content_type", "size")


@admin.register(MediaImage)
class MediaImageAdmin(admin.ModelAdmin):
    """Admin configuration for MediaImage model."""

    list_display = ("title", "image", "alt_text", "created_at")
    search_fields = ("title", "alt_text")
    readonly_fields = ("created_at", "updated_at")
