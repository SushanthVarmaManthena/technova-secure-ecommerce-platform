"""
Cart and wishlist models for TechNova e-commerce platform.

This module defines the CartItem and WishlistItem models for managing
user shopping carts and product wishlists.
"""

import uuid
from django.db import models
from django.conf import settings
from catalog.models import Product


class CartItem(models.Model):
    """
    Shopping cart item linking a user to a product with quantity and variant info.

    Attributes:
        id (UUID): Unique cart item identifier
        user (ForeignKey): User who owns this cart item
        product (ForeignKey): Product added to cart
        quantity (int): Number of units
        color (str): Selected product color variant (optional)
        size (str): Selected product size variant (optional)
        created_at (DateTime): When the item was added to cart
        updated_at (DateTime): Last modification timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, related_name="cart_items", on_delete=models.CASCADE
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1)
    color = models.CharField(max_length=50, null=True, blank=True)
    size = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "product"]),
        ]

    def __str__(self):
        """Return a string representation of the cart item."""
        return f"{self.user.email} - {self.product.title}"


class WishlistItem(models.Model):
    """
    Wishlist item linking a user to a saved product.

    Attributes:
        id (UUID): Unique wishlist item identifier
        user (ForeignKey): User who owns this wishlist item
        product (ForeignKey): Product saved to wishlist
        quantity (int): Number of units (optional, for future use)
        color (str): Selected product color variant (optional)
        created_at (DateTime): When the item was added to wishlist
        updated_at (DateTime): Last modification timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        related_name="wishlist_items",
        on_delete=models.CASCADE,
    )
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1, null=True, blank=True)
    color = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "product"]),
        ]

    def __str__(self):
        """Return a string representation of the wishlist item."""
        return f"{self.user.email} - {self.product.title}"
