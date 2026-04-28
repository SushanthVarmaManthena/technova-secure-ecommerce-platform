"""
Django admin configuration for blog app.
"""

from django.contrib import admin
from .models import Blog, BlogCategory


@admin.register(BlogCategory)
class BlogCategoryAdmin(admin.ModelAdmin):
    """Admin configuration for BlogCategory model."""

    list_display = ("name", "slug", "created_at", "updated_at")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Blog)
class BlogAdmin(admin.ModelAdmin):
    """Admin configuration for Blog model."""

    list_display = (
        "title",
        "slug",
        "category",
        "author",
        "is_active",
        "is_featured",
        "is_popular",
        "created_at",
    )
    list_filter = ("is_active", "is_featured", "is_popular", "category", "created_at")
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "content", "meta_title")
    raw_id_fields = ("author", "image")
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (None, {"fields": ("title", "slug", "content", "image")}),
        ("Categorization", {"fields": ("category", "author", "tags")}),
        ("Status", {"fields": ("is_active", "is_featured", "is_popular")}),
        ("SEO", {"fields": ("meta_title", "meta_description")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )
