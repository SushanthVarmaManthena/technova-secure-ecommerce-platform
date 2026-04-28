"""
Catalog serializers for TechNova e-commerce platform.

This module provides serializers for catalog models including Category,
Product, ProductVariant, and Review with nested representations.
"""

from media_library.models import MediaImage
from rest_framework import serializers
from django.contrib.auth import get_user_model
from core.utils import get_absolute_url

from catalog.models import Category, Product, ProductVariant, Review

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Minimal user serializer for review author representation."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "image", "phone_number")

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        return data


class CategorySerializer(serializers.ModelSerializer):
    """
    Serializer for Category model with recursive children.

    Includes nested child categories allowing the full category tree
    to be represented in a single response.
    Validates slug uniqueness.
    """

    slug = serializers.SlugField()
    parent = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), required=False, allow_null=True
    )
    image = serializers.PrimaryKeyRelatedField(
        queryset=MediaImage.objects.all(), required=False, allow_null=True
    )
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = (
            "id",
            "name",
            "slug",
            "parent",
            "image",
            "description",
            "is_featured",
            "children",
            "created_at",
            "updated_at",
        )

    def validate_slug(self, value):
        """Check if slug already exists."""
        instance = self.instance
        if (
            Category.objects.filter(slug=value)
            .exclude(pk=instance.pk if instance else None)
            .exists()
        ):
            raise serializers.ValidationError(
                "A category with this slug already exists."
            )
        return value

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL and nest parent."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)

        # Ensure parent has name and id for the frontend
        if instance.parent:
            data["parent"] = {
                "id": str(instance.parent.id),
                "name": instance.parent.name,
            }
        return data

    def get_children(self, obj):
        """
        Recursively serialize child categories.

        Args:
            obj (Category): Category instance

        Returns:
            list: Serialized child categories or empty list
        """
        if obj.children.exists():
            return CategorySerializer(obj.children.all(), many=True).data
        return []


class ProductVariantSerializer(serializers.ModelSerializer):
    """
    Serializer for ProductVariant model.
    Validates SKU uniqueness.
    """

    class Meta:
        model = ProductVariant
        fields = (
            "id",
            "product",
            "sku",
            "color",
            "size",
            "image",
            "price_override",
            "quantity",
            "is_default",
            "created_at",
            "updated_at",
        )

    def validate_sku(self, value):
        """Check if SKU already exists."""
        instance = self.instance
        if (
            ProductVariant.objects.filter(sku=value)
            .exclude(pk=instance.pk if instance else None)
            .exists()
        ):
            raise serializers.ValidationError("A variant with this SKU already exists.")
        return value

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        return data


class ReviewSerializer(serializers.ModelSerializer):
    """Serializer for Review model with nested user data."""

    user = UserSerializer(read_only=True)

    class Meta:
        model = Review
        fields = (
            "id",
            "product",
            "user",
            "ratings",
            "comment",
            "is_approved",
            "created_at",
            "updated_at",
        )


class ProductSerializer(serializers.ModelSerializer):
    """
    Full product serializer with nested category, variants, reviews, and computed fields.

    Includes aggregated rating statistics computed from approved reviews.
    Validates slug uniqueness.
    """

    category = serializers.PrimaryKeyRelatedField(queryset=Category.objects.all())
    variants = ProductVariantSerializer(
        source="product_variants", many=True, read_only=True
    )
    reviews = ReviewSerializer(many=True, read_only=True)
    avg_rating = serializers.SerializerMethodField()
    total_reviews = serializers.SerializerMethodField()

    class Meta:
        model = Product
        fields = (
            "id",
            "title",
            "slug",
            "sku",
            "description",
            "short_description",
            "price",
            "discounted_price",
            "stock_quantity",
            "category",
            "is_featured",
            "is_new_arrival",
            "is_best_seller",
            "is_active",
            "meta_title",
            "meta_description",
            "created_at",
            "updated_at",
            "variants",
            "reviews",
            "avg_rating",
            "total_reviews",
        )

    def to_representation(self, instance):
        """Override to representation to show nested category."""
        data = super().to_representation(instance)
        data["category"] = CategorySerializer(instance.category).data
        return data

    def validate_slug(self, value):
        """Check if slug already exists."""
        instance = self.instance
        if (
            Product.objects.filter(slug=value)
            .exclude(pk=instance.pk if instance else None)
            .exists()
        ):
            raise serializers.ValidationError(
                "A product with this slug already exists."
            )
        return value

    def validate_sku(self, value):
        """Check if SKU already exists."""
        instance = self.instance
        if (
            Product.objects.filter(sku=value)
            .exclude(pk=instance.pk if instance else None)
            .exists()
        ):
            raise serializers.ValidationError("A product with this SKU already exists.")
        return value

    def get_avg_rating(self, obj):
        """
        Calculate average rating from approved reviews.

        Args:
            obj (Product): Product instance

        Returns:
            float: Average rating or 0 if no approved reviews
        """
        reviews = obj.reviews.filter(is_approved=True)
        if reviews.exists():
            return sum([r.ratings for r in reviews]) / reviews.count()
        return 0

    def get_total_reviews(self, obj):
        """
        Get total count of approved reviews.

        Args:
            obj (Product): Product instance

        Returns:
            int: Number of approved reviews
        """
        return obj.reviews.filter(is_approved=True).count()
