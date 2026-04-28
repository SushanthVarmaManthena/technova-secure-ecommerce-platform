"""
Image processing utilities for TechNova media library.

This module provides utilities for image variant generation, processing,
and optimization using Pillow.
"""

import os
from typing import Tuple, Dict, Optional
from PIL import Image, ImageOps
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
import io


class ImageProcessor:
    """
    Handles image processing operations including resizing, cropping, and optimization.
    """

    # Standard variant sizes
    VARIANT_SIZES = {
        "thumbnail": (150, 150),
        "medium": (400, 400),
        "large": (800, 800),
    }

    # Quality settings for different variants
    QUALITY_SETTINGS = {
        "thumbnail": 85,
        "medium": 90,
        "large": 95,
    }

    @classmethod
    def create_variant(
        cls, image_file, size_name: str, output_format: str = "JPEG"
    ) -> ContentFile:
        """
        Create a variant of the given image.

        Args:
            image_file: Django file object or file path
            size_name: Name of the variant size ('thumbnail', 'medium', 'large')
            output_format: Output image format (default: 'JPEG')

        Returns:
            ContentFile: Processed image as Django ContentFile
        """
        if size_name not in cls.VARIANT_SIZES:
            raise ValueError(f"Unknown variant size: {size_name}")

        target_size = cls.VARIANT_SIZES[size_name]
        quality = cls.QUALITY_SETTINGS[size_name]

        # Open the image
        if hasattr(image_file, "read"):
            image = Image.open(image_file)
        else:
            image = Image.open(image_file)

        # Convert to RGB if necessary (for JPEG output)
        if output_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
            # Create white background for transparent images
            background = Image.new("RGB", image.size, (255, 255, 255))
            if image.mode == "P":
                image = image.convert("RGBA")
            background.paste(
                image, mask=image.split()[-1] if image.mode == "RGBA" else None
            )
            image = background
        elif image.mode not in ("RGB", "RGBA"):
            image = image.convert("RGB")

        # Apply EXIF orientation
        image = ImageOps.exif_transpose(image)

        # Resize with smart cropping
        processed_image = cls._smart_resize(image, target_size)

        # Save to bytes
        output = io.BytesIO()
        processed_image.save(
            output, format=output_format, quality=quality, optimize=True
        )
        output.seek(0)

        return ContentFile(output.getvalue())

    @classmethod
    def _smart_resize(
        cls, image: Image.Image, target_size: Tuple[int, int]
    ) -> Image.Image:
        """
        Resize image with smart cropping to maintain aspect ratio and focus.

        Args:
            image: PIL Image object
            target_size: Target dimensions (width, height)

        Returns:
            PIL Image: Resized and cropped image
        """
        target_width, target_height = target_size
        original_width, original_height = image.size

        # Calculate aspect ratios
        target_ratio = target_width / target_height
        original_ratio = original_width / original_height

        if original_ratio > target_ratio:
            # Image is wider than target - crop width
            new_height = original_height
            new_width = int(original_height * target_ratio)
            left = (original_width - new_width) // 2
            top = 0
            right = left + new_width
            bottom = original_height
        else:
            # Image is taller than target - crop height
            new_width = original_width
            new_height = int(original_width / target_ratio)
            left = 0
            top = (original_height - new_height) // 2
            right = original_width
            bottom = top + new_height

        # Crop to target aspect ratio
        cropped = image.crop((left, top, right, bottom))

        # Resize to target dimensions
        resized = cropped.resize(target_size, Image.Resampling.LANCZOS)

        return resized

    @classmethod
    def get_image_info(cls, image_file) -> Dict[str, any]:
        """
        Extract metadata from an image file.

        Args:
            image_file: Django file object or file path

        Returns:
            Dict containing width, height, format, and file_size
        """
        if hasattr(image_file, "read"):
            image_file.seek(0)
            image = Image.open(image_file)
            file_size = image_file.size if hasattr(image_file, "size") else None
        else:
            image = Image.open(image_file)
            file_size = (
                os.path.getsize(image_file) if os.path.exists(image_file) else None
            )

        return {
            "width": image.width,
            "height": image.height,
            "format": image.format,
            "mode": image.mode,
            "file_size": file_size,
        }

    @classmethod
    def validate_image(cls, image_file) -> bool:
        """
        Validate that a file is a valid image.

        Args:
            image_file: Django file object or file path

        Returns:
            bool: True if valid image, False otherwise
        """
        try:
            if hasattr(image_file, "read"):
                image_file.seek(0)
                image = Image.open(image_file)
            else:
                image = Image.open(image_file)
            image.verify()
            return True
        except Exception:
            return False


def get_variant_filename(original_filename: str, variant_size: str) -> str:
    """
    Generate filename for image variant.

    Args:
        original_filename: Original file name
        variant_size: Variant size name

    Returns:
        str: Variant filename
    """
    name, ext = os.path.splitext(original_filename)
    if variant_size == "original":
        return original_filename
    return f"{name}_{variant_size}{ext}"


def calculate_file_hash(file_obj) -> str:
    """
    Calculate MD5 hash of file content for duplicate detection.

    Args:
        file_obj: File object

    Returns:
        str: MD5 hash string
    """
    import hashlib

    if hasattr(file_obj, "read"):
        file_obj.seek(0)
        content = file_obj.read()
        file_obj.seek(0)
    else:
        with open(file_obj, "rb") as f:
            content = f.read()

    return hashlib.md5(content).hexdigest()
