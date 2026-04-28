"""
Content serializers for TechNova e-commerce platform.

This module provides serializers for content models including
HeroBanner, HeroSlider, Countdown, Testimonial, and PromotionalBanner
with nested product details and proper URL handling.
"""

from rest_framework import serializers
from .models import HeroBanner, HeroSlider, Countdown, Testimonial, PromotionalBanner
from catalog.serializers import ProductSerializer
from core.utils import get_absolute_url


class HeroBannerSerializer(serializers.ModelSerializer):
    """Serializer for HeroBanner model with nested product data."""

    product = ProductSerializer(read_only=True)

    class Meta:
        model = HeroBanner
        fields = (
            "id",
            "image",
            "title",
            "subtitle",
            "link",
            "product",
            "is_active",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        return data


class HeroSliderSerializer(serializers.ModelSerializer):
    """Serializer for HeroSlider model with nested product data."""

    product = ProductSerializer(read_only=True)

    class Meta:
        model = HeroSlider
        fields = (
            "id",
            "image",
            "title",
            "subtitle",
            "link",
            "product",
            "order",
            "is_active",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        return data


class CountdownSerializer(serializers.ModelSerializer):
    """Serializer for Countdown timer model with nested product data."""

    product = ProductSerializer(read_only=True)

    class Meta:
        model = Countdown
        fields = (
            "id",
            "expire_date",
            "title",
            "product",
            "is_active",
            "created_at",
            "updated_at",
        )


class TestimonialSerializer(serializers.ModelSerializer):
    """Serializer for Testimonial model with author image URL handling."""

    # Frontend expects these field names to match testimonialsData.ts
    authorName = serializers.CharField(source="author_name", read_only=True)
    authorRole = serializers.CharField(source="author_role", read_only=True)
    authorImg = serializers.SerializerMethodField()

    class Meta:
        model = Testimonial
        fields = (
            "id",
            "review",
            "authorName",
            "authorRole",
            "authorImg",
            "order",
            "is_active",
            "created_at",
            "updated_at",
        )

    def get_authorImg(self, obj):
        """Get absolute URL for author image or return fallback."""
        if obj.author_image:
            return get_absolute_url(obj.author_image.url)
        # Return fallback image path that matches frontend expectations
        return "/images/users/portrait-male-01.jpg"


class PromotionalBannerSerializer(serializers.ModelSerializer):
    """Serializer for PromotionalBanner model with image URL handling."""

    # Frontend expects these field names
    imageUrl = serializers.SerializerMethodField()
    buttonText = serializers.CharField(source="button_text", read_only=True)
    backgroundColor = serializers.CharField(source="background_color", read_only=True)
    textColor = serializers.CharField(source="text_color", read_only=True)
    rightAlign = serializers.BooleanField(source="right_align", read_only=True)
    buttonColor = serializers.CharField(source="button_color", read_only=True)
    type = serializers.CharField(source="banner_type", read_only=True)
    product = ProductSerializer(read_only=True)

    class Meta:
        model = PromotionalBanner
        fields = (
            "id",
            "title",
            "subtitle",
            "description",
            "imageUrl",
            "link",
            "buttonText",
            "backgroundColor",
            "textColor",
            "discount",
            "type",
            "rightAlign",
            "buttonColor",
            "product",
            "order",
            "is_active",
            "created_at",
            "updated_at",
        )

    def get_imageUrl(self, obj):
        """Get absolute URL for promotional banner image."""
        # Prefer product image if available
        if obj.product and hasattr(obj.product, "product_variants"):
            variants = obj.product.product_variants.all()
            if variants:
                default_variant = variants.filter(is_default=True).first()
                if default_variant and default_variant.image:
                    return get_absolute_url(default_variant.image.url)
                # Fall back to first variant if no default
                first_variant = variants.first()
                if first_variant and first_variant.image:
                    return get_absolute_url(first_variant.image.url)

        # Fall back to banner image
        if obj.image:
            return get_absolute_url(obj.image.url)

        # Return fallback image path
        return "/images/placeholder-promo.jpg"
