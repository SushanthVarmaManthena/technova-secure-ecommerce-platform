"""
Django admin configuration for content app.
"""

from django.contrib import admin
from .models import HeroBanner, HeroSlider, Countdown, Testimonial, PromotionalBanner


@admin.register(HeroBanner)
class HeroBannerAdmin(admin.ModelAdmin):
    """Admin configuration for HeroBanner model."""

    list_display = ("title", "subtitle", "link", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("title", "subtitle", "link")
    raw_id_fields = ("image", "product")
    readonly_fields = ("created_at", "updated_at")


@admin.register(HeroSlider)
class HeroSliderAdmin(admin.ModelAdmin):
    """Admin configuration for HeroSlider model."""

    list_display = ("title", "subtitle", "link", "order", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("title", "subtitle", "link")
    raw_id_fields = ("image", "product")
    readonly_fields = ("created_at", "updated_at")
    ordering = ("order",)


@admin.register(Countdown)
class CountdownAdmin(admin.ModelAdmin):
    """Admin configuration for Countdown model."""

    list_display = ("title", "product", "expire_date", "is_active", "created_at")
    list_filter = ("is_active",)
    search_fields = ("title", "product__title")
    raw_id_fields = ("product",)
    readonly_fields = ("created_at", "updated_at")


@admin.register(Testimonial)
class TestimonialAdmin(admin.ModelAdmin):
    """Admin configuration for Testimonial model."""

    list_display = (
        "author_name",
        "author_role",
        "review_preview",
        "order",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active",)
    search_fields = ("author_name", "author_role", "review")
    raw_id_fields = ("author_image",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("order",)

    def review_preview(self, obj):
        """Return truncated review for list display."""
        return obj.review[:50] + "..." if len(obj.review) > 50 else obj.review

    review_preview.short_description = "Review Preview"


@admin.register(PromotionalBanner)
class PromotionalBannerAdmin(admin.ModelAdmin):
    """Admin configuration for PromotionalBanner model."""

    list_display = (
        "title",
        "banner_type",
        "discount",
        "order",
        "is_active",
        "created_at",
    )
    list_filter = ("is_active", "banner_type", "right_align")
    search_fields = ("title", "subtitle", "description", "discount")
    raw_id_fields = ("image",)
    readonly_fields = ("created_at", "updated_at")
    ordering = ("order",)
