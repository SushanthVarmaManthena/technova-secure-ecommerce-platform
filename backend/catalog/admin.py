"""
Django admin configuration for catalog app.
"""

from django.contrib import admin
from .models import Category, Product, ProductVariant, Review


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """Admin configuration for Category model."""

    list_display = ("name", "slug", "parent", "is_featured", "is_active", "created_at")
    list_filter = ("is_featured", "is_active")
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ("name", "description")
    raw_id_fields = ("parent", "image")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """Admin configuration for Product model."""

    list_display = (
        "title",
        "sku",
        "category",
        "price",
        "discounted_price",
        "stock_quantity",
        "is_featured",
        "is_new_arrival",
        "is_best_seller",
        "is_active",
        "created_at",
    )
    list_filter = (
        "is_active",
        "is_featured",
        "is_new_arrival",
        "is_best_seller",
        "category",
    )
    prepopulated_fields = {"slug": ("title",)}
    search_fields = ("title", "sku", "description", "meta_title")
    raw_id_fields = ("category",)
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        (
            None,
            {"fields": ("title", "slug", "sku", "description", "short_description")},
        ),
        (
            "Pricing & Inventory",
            {"fields": ("price", "discounted_price", "stock_quantity", "category")},
        ),
        (
            "Status",
            {
                "fields": (
                    "is_featured",
                    "is_new_arrival",
                    "is_best_seller",
                    "is_active",
                )
            },
        ),
        ("SEO", {"fields": ("meta_title", "meta_description")}),
        ("Timestamps", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ProductVariant)
class ProductVariantAdmin(admin.ModelAdmin):
    """Admin configuration for ProductVariant model."""

    list_display = (
        "product",
        "sku",
        "color",
        "size",
        "price_override",
        "quantity",
        "is_default",
        "created_at",
    )
    list_filter = ("color", "size", "is_default")
    search_fields = ("product__title", "sku")
    raw_id_fields = ("product", "image")
    readonly_fields = ("created_at", "updated_at")


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    """Admin configuration for Review model."""

    list_display = ("product", "user", "ratings", "is_approved", "created_at")
    list_filter = ("is_approved", "ratings")
    search_fields = ("product__title", "user__email", "comment")
    raw_id_fields = ("product", "user")
    readonly_fields = ("created_at", "updated_at")
    actions = ["approve_reviews", "disapprove_reviews"]

    def approve_reviews(self, request, queryset):
        """Approve selected reviews."""
        queryset.update(is_approved=True)

    approve_reviews.short_description = "Approve selected reviews"

    def disapprove_reviews(self, request, queryset):
        """Disapprove selected reviews."""
        queryset.update(is_approved=False)

    disapprove_reviews.short_description = "Disapprove selected reviews"
