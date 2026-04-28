"""
Django admin configuration for cart_wishlist app.
"""

from django.contrib import admin
from .models import CartItem, WishlistItem


@admin.register(CartItem)
class CartItemAdmin(admin.ModelAdmin):
    """Admin configuration for CartItem model."""

    list_display = (
        "user",
        "product",
        "quantity",
        "color",
        "size",
        "created_at",
        "updated_at",
    )
    list_filter = ("created_at", "color", "size")
    search_fields = ("user__email", "product__title")
    raw_id_fields = ("user", "product")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"


@admin.register(WishlistItem)
class WishlistItemAdmin(admin.ModelAdmin):
    """Admin configuration for WishlistItem model."""

    list_display = ("user", "product", "quantity", "color", "created_at", "updated_at")
    list_filter = ("created_at", "color")
    search_fields = ("user__email", "product__title")
    raw_id_fields = ("user", "product")
    readonly_fields = ("created_at", "updated_at")
    date_hierarchy = "created_at"
