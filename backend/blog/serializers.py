"""
Blog serializers for TechNova e-commerce platform.

This module provides serializers for Blog and BlogCategory models,
including nested author and category representations.
"""

from rest_framework import serializers
from .models import Blog, BlogCategory
from django.contrib.auth import get_user_model
from core.utils import get_absolute_url

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """Minimal user serializer for blog author representation."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name", "image")

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        else:
            data["image"] = None
        return data


class BlogCategorySerializer(serializers.ModelSerializer):
    """
    Serializer for BlogCategory model.

    Includes an annotated post_count field showing the number
    of active posts in each category.
    """

    post_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = BlogCategory
        fields = (
            "id",
            "name",
            "slug",
            "post_count",
            "created_at",
            "updated_at",
        )


class BlogSerializer(serializers.ModelSerializer):
    """
    Serializer for Blog model with nested category and author data.

    Provides full representation of a blog post including nested
    category details and author profile information.
    """

    category = BlogCategorySerializer(read_only=True)
    author = UserSerializer(read_only=True)
    mainImage = serializers.SerializerMethodField()
    imageUrl = serializers.SerializerMethodField()

    class Meta:
        model = Blog
        fields = (
            "id",
            "title",
            "slug",
            "content",
            "image",
            "mainImage",
            "imageUrl",
            "category",
            "author",
            "tags",
            "is_active",
            "is_featured",
            "is_popular",
            "meta_title",
            "meta_description",
            "created_at",
            "updated_at",
        )

    def get_mainImage(self, obj):
        if obj.image:
            return get_absolute_url(obj.image.url)
        return None

    def get_imageUrl(self, obj):
        if obj.image:
            return get_absolute_url(obj.image.url)
        return None
