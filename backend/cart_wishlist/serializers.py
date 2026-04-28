"""
Cart and wishlist serializers for TechNova e-commerce platform.

This module provides serializers for CartItem and WishlistItem models,
with nested product details for read operations.
"""

from rest_framework import serializers
from .models import CartItem, WishlistItem
from catalog.serializers import ProductSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """
    Serializer for CartItem model.

    Provides nested product details for read operations and accepts
    a write-only product_id UUID for create operations.
    """

    product = ProductSerializer(read_only=True)
    product_id = serializers.UUIDField(write_only=True)

    class Meta:
        model = CartItem
        fields = (
            "id",
            "user",
            "product",
            "product_id",
            "quantity",
            "color",
            "size",
            "created_at",
            "updated_at",
        )


class WishlistItemSerializer(serializers.ModelSerializer):
    """
    Serializer for WishlistItem model.

    Provides nested product details for read operations and accepts
    a write-only product_id UUID for create operations.
    """

    product = ProductSerializer(read_only=True)
    product_id = serializers.UUIDField(write_only=True)
    # Frontend expected fields
    productId = serializers.SerializerMethodField()
    productTitle = serializers.SerializerMethodField()
    productSlug = serializers.SerializerMethodField()
    productImage = serializers.SerializerMethodField()
    price = serializers.SerializerMethodField()

    class Meta:
        model = WishlistItem
        fields = (
            "id",
            "user",
            "product",
            "product_id",
            "productId",
            "productTitle",
            "productSlug",
            "productImage",
            "price",
            "quantity",
            "color",
            "created_at",
            "updated_at",
        )

    def get_productId(self, obj):
        return obj.product.id if obj.product else None

    def get_productTitle(self, obj):
        return obj.product.title if obj.product else None

    def get_productSlug(self, obj):
        return obj.product.slug if obj.product else None

    def get_productImage(self, obj):
        # Get image from the product's default variant or first variant
        if obj.product:
            # Try to get the default variant first
            default_variant = obj.product.product_variants.filter(
                is_default=True
            ).first()
            if default_variant and default_variant.image:
                return default_variant.image.url
            # Fall back to first variant
            first_variant = obj.product.product_variants.first()
            if first_variant and first_variant.image:
                return first_variant.image.url
        return None

    def get_price(self, obj):
        return obj.product.price if obj.product else 0
