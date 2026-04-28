"""
Media library models for TechNova e-commerce platform.

This module defines the MediaFile and MediaImage models for centralized
media asset management across the platform.
"""

import uuid
import os
from django.db import models
from django.utils import timezone
from config.utils import get_upload_path, get_variant_upload_path


def get_variant_upload_path(instance, filename):
    """
    Generate organized path for image variants.
    Format: uploads/media_library/imagevariant/<content_type>/{size_name}/{uuid}_{size}.ext
    """
    # Import here to avoid circular imports
    from config.utils import get_variant_upload_path as utils_get_variant_upload_path

    return utils_get_variant_upload_path(instance, filename)


class MediaFile(models.Model):
    """
    Generic file asset (non-image) stored in the media library.

    Used for documents, downloads, and other non-image file types.
    Files are stored using the get_upload_path utility which organizes
    them by content type.

    Attributes:
        id (UUID): Unique file identifier
        file (FileField): The uploaded file
        title (str): Optional display title
        description (str): Optional description
        content_type (str): MIME type of the file
        size (int): File size in bytes (optional)
        created_at (DateTime): Upload timestamp
        updated_at (DateTime): Last modification timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    file = models.FileField(upload_to=get_upload_path)
    title = models.CharField(max_length=255, blank=True)
    description = models.TextField(blank=True)
    content_type = models.CharField(max_length=100, blank=True)
    size = models.PositiveBigIntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["content_type"]),
            models.Index(fields=["-created_at"]),
        ]

    @property
    def url(self) -> str | None:
        """
        Get the public URL for the file.

        Returns:
            str: File URL, or None if no file is attached
        """
        if not self.file:
            return None
        return self.file.url

    def __str__(self) -> str:
        """Return the file title or filename."""
        return self.title or self.file.name


class MediaImage(models.Model):
    """
    Image asset stored in the media library.

    Used for product images, category images, blog images, and other
    visual assets throughout the platform. Images are stored using the
    get_upload_path utility.

    Attributes:
        id (UUID): Unique image identifier
        image (ImageField): The uploaded image
        alt_text (str): Accessibility alt text
        title (str): Optional display title
        file_size (int): File size in bytes
        width (int): Image width in pixels
        height (int): Image height in pixels
        mime_type (str): MIME type of the image
        has_variants (bool): Whether variants have been generated
        variant_sizes (list): List of available variant sizes
        created_at (DateTime): Upload timestamp
        updated_at (DateTime): Last modification timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    image = models.ImageField(upload_to=get_upload_path)
    alt_text = models.CharField(max_length=255, blank=True)
    title = models.CharField(max_length=255, blank=True)

    # Enhanced metadata fields
    file_size = models.PositiveBigIntegerField(null=True, blank=True)
    width = models.PositiveIntegerField(null=True, blank=True)
    height = models.PositiveIntegerField(null=True, blank=True)
    mime_type = models.CharField(max_length=100, blank=True)

    # Variant tracking fields
    has_variants = models.BooleanField(default=False)
    variant_sizes = models.JSONField(default=list, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["-created_at"]),
            models.Index(fields=["has_variants"]),
            models.Index(fields=["mime_type"]),
        ]

    @property
    def url(self) -> str | None:
        """
        Get the public URL for the image.

        Returns:
            str: Image URL, or None if no image is attached
        """
        if not self.image:
            return None
        return self.image.url

    def get_variant_url(self, size_name: str) -> str | None:
        """
        Get URL for a specific variant size.

        Args:
            size_name: Name of the variant ('thumbnail', 'medium', 'large')

        Returns:
            str: Variant URL, or None if variant doesn't exist
        """
        if size_name == "original":
            return self.url

        try:
            variant = self.variants.get(size_name=size_name)
            return variant.url
        except ImageVariant.DoesNotExist:
            return None

    def get_all_variant_urls(self) -> dict:
        """
        Get URLs for all available variants.

        Returns:
            dict: Mapping of size names to URLs
        """
        urls = {"original": self.url}

        for variant in self.variants.all():
            urls[variant.size_name] = variant.url

        return urls

    def __str__(self) -> str:
        """Return the image title or filename."""
        return self.title or self.image.name


class ImageVariant(models.Model):
    """
    Image variant (different sizes) of a MediaImage.

    Stores different sized versions of the same image for performance
    optimization and responsive design.

    Attributes:
        id (UUID): Unique variant identifier
        parent_image (ForeignKey): Reference to the original MediaImage
        size_name (str): Name of the variant size ('thumbnail', 'medium', 'large')
        image_file (ImageField): The variant image file
        width (int): Variant width in pixels
        height (int): Variant height in pixels
        file_size (int): Variant file size in bytes
        created_at (DateTime): Creation timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    parent_image = models.ForeignKey(
        MediaImage, on_delete=models.CASCADE, related_name="variants"
    )
    size_name = models.CharField(max_length=50)  # thumbnail, medium, large
    image_file = models.ImageField(upload_to=get_variant_upload_path)
    width = models.PositiveIntegerField()
    height = models.PositiveIntegerField()
    file_size = models.PositiveBigIntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ["parent_image", "size_name"]
        indexes = [
            models.Index(fields=["parent_image", "size_name"]),
            models.Index(fields=["-created_at"]),
        ]

    @property
    def url(self) -> str | None:
        """
        Get the public URL for the variant image.

        Returns:
            str: Variant URL, or None if no image is attached
        """
        if not self.image_file:
            return None
        return self.image_file.url

    def __str__(self) -> str:
        """Return descriptive string for the variant."""
        return f"{self.parent_image.title or 'Image'} - {self.size_name} ({self.width}x{self.height})"
