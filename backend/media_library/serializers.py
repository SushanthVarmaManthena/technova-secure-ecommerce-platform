"""
Media library serializers for TechNova e-commerce platform.

This module provides serializers for MediaFile and MediaImage models
used in the centralized media asset management system with enhanced
variant support.
"""

from rest_framework import serializers
from .models import MediaFile, MediaImage, ImageVariant
from .services import ImageVariantService
from core.utils import get_absolute_url


class MediaFileSerializer(serializers.ModelSerializer):
    """Serializer for MediaFile model (non-image files)."""

    class Meta:
        model = MediaFile
        fields = (
            "id",
            "file",
            "title",
            "description",
            "content_type",
            "size",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        """Convert relative file URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.file:
            data["file"] = get_absolute_url(instance.file.url)
        return data


class ImageVariantSerializer(serializers.ModelSerializer):
    """Serializer for ImageVariant model."""

    url = serializers.SerializerMethodField()

    class Meta:
        model = ImageVariant
        fields = (
            "id",
            "size_name",
            "url",
            "width",
            "height",
            "file_size",
            "created_at",
        )

    def get_url(self, obj):
        """Get absolute URL for variant image."""
        if obj.image_file:
            return get_absolute_url(obj.image_file.url)
        return None


class MediaImageSerializer(serializers.ModelSerializer):
    """Enhanced serializer for MediaImage model with variant support."""

    variants = serializers.SerializerMethodField()
    variant_urls = serializers.SerializerMethodField()

    class Meta:
        model = MediaImage
        fields = (
            "id",
            "image",
            "alt_text",
            "title",
            "file_size",
            "width",
            "height",
            "mime_type",
            "has_variants",
            "variant_sizes",
            "variants",
            "variant_urls",
            "created_at",
            "updated_at",
        )

    def to_representation(self, instance):
        """Convert relative image URL to absolute URL."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.url)
        return data

    def get_variants(self, obj):
        """Get detailed variant information."""
        variants = obj.variants.all()
        return ImageVariantSerializer(variants, many=True).data

    def get_variant_urls(self, obj):
        """Get all variant URLs including original."""
        return ImageVariantService.get_all_variant_urls(obj)


class MediaImageCreateSerializer(serializers.ModelSerializer):
    """Serializer for creating MediaImage with validation."""

    generate_variants = serializers.BooleanField(default=True, write_only=True)
    content_type = serializers.CharField(
        max_length=50,
        required=False,
        write_only=True,
        help_text="Content type for organizing uploads (e.g., 'products', 'blogs', 'banners')",
    )

    class Meta:
        model = MediaImage
        fields = (
            "image",
            "alt_text",
            "title",
            "generate_variants",
            "content_type",
        )


class MediaImageBulkCreateSerializer(serializers.Serializer):
    """Serializer for bulk image creation."""

    images = serializers.ListField(
        child=serializers.ImageField(),
        min_length=1,
        max_length=10,  # Limit bulk uploads
    )
    alt_texts = serializers.ListField(
        child=serializers.CharField(max_length=255, allow_blank=True), required=False
    )
    titles = serializers.ListField(
        child=serializers.CharField(max_length=255, allow_blank=True), required=False
    )
    generate_variants = serializers.BooleanField(default=True)
    content_type = serializers.CharField(
        max_length=50,
        required=False,
        help_text="Content type for organizing uploads (e.g., 'products', 'blogs', 'banners')",
    )

    def validate(self, data):
        """Validate that list lengths match."""
        images_count = len(data["images"])

        if "alt_texts" in data and len(data["alt_texts"]) != images_count:
            raise serializers.ValidationError(
                "Number of alt_texts must match number of images"
            )

        if "titles" in data and len(data["titles"]) != images_count:
            raise serializers.ValidationError(
                "Number of titles must match number of images"
            )

        return data


class MediaImageUpdateSerializer(serializers.ModelSerializer):
    """Serializer for updating MediaImage metadata only."""

    class Meta:
        model = MediaImage
        fields = (
            "alt_text",
            "title",
        )


class MediaStatisticsSerializer(serializers.Serializer):
    """Serializer for media library statistics."""

    total_images = serializers.IntegerField()
    total_files = serializers.IntegerField()
    total_variants = serializers.IntegerField()
    images_with_variants = serializers.IntegerField()
    orphaned_files = serializers.IntegerField()
    storage_usage = serializers.DictField()


class CleanupResultSerializer(serializers.Serializer):
    """Serializer for cleanup operation results."""

    files_found = serializers.IntegerField()
    files_deleted = serializers.IntegerField()
    bytes_freed = serializers.IntegerField()
    directories_removed = serializers.IntegerField()
    errors = serializers.IntegerField()
