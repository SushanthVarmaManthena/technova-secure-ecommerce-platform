"""
Image variant service for TechNova media library.

This service handles the creation, management, and retrieval of image variants
for different display sizes and use cases.
"""

import logging
from typing import Dict, List, Optional, Tuple
from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import default_storage
from django.db import transaction
from django.contrib.auth import get_user_model
from PIL import Image

from ..models import MediaImage, ImageVariant
from ..utils import ImageProcessor

logger = logging.getLogger(__name__)
User = get_user_model()


class ImageVariantService:
    """
    Service for managing image variants (thumbnails, medium, large sizes).
    """

    # Standard variant sizes from settings or defaults
    VARIANT_SIZES = getattr(settings, "MEDIA_ENHANCEMENT", {}).get(
        "VARIANT_SIZES",
        {
            "thumbnail": (150, 150),
            "medium": (400, 400),
            "large": (800, 800),
        },
    )

    @staticmethod
    def _send_notification(
        user, title: str, message: str, notification_type: str = "system"
    ):
        """
        Send a notification to a user about variant operations.

        Args:
            user: User to notify (can be None for system operations)
            title: Notification title
            message: Notification message
            notification_type: Type of notification
        """
        if not user:
            return

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title=title,
                message=message,
                notification_type=notification_type,
            )
        except Exception as e:
            logger.warning(f"Failed to send variant notification: {e}")

    @classmethod
    def create_all_variants(
        cls, media_image: MediaImage, user=None
    ) -> Dict[str, ImageVariant]:
        """
        Create all standard variants for a MediaImage.

        Args:
            media_image: MediaImage instance to create variants for
            user: User creating variants (for notifications)

        Returns:
            Dict mapping variant size names to ImageVariant instances
        """
        variants = {}

        if not media_image.image:
            logger.warning(f"MediaImage {media_image.id} has no image file")
            return variants

        logger.info(f"Creating all variants for MediaImage {media_image.id}")

        try:
            with transaction.atomic():
                for size_name in cls.VARIANT_SIZES.keys():
                    variant = cls.create_variant(media_image, size_name)
                    if variant:
                        variants[size_name] = variant

                # Update parent image metadata
                media_image.has_variants = len(variants) > 0
                media_image.variant_sizes = list(variants.keys())
                media_image.save(update_fields=["has_variants", "variant_sizes"])

        except Exception as e:
            logger.error(
                f"Error creating variants for MediaImage {media_image.id}: {e}"
            )
            # Clean up any partially created variants
            cls.delete_all_variants(media_image)

            # Send error notification
            if user:
                cls._send_notification(
                    user=user,
                    title="Variant Generation Failed",
                    message=f"Failed to generate image variants: {str(e)}",
                    notification_type="system",
                )

            raise

        logger.info(
            f"Successfully created {len(variants)} variants for MediaImage {media_image.id}"
        )
        return variants

    @classmethod
    def create_variant(
        cls, media_image: MediaImage, size_name: str
    ) -> Optional[ImageVariant]:
        """
        Create a single variant for a MediaImage.

        Args:
            media_image: MediaImage instance
            size_name: Name of the variant size ('thumbnail', 'medium', 'large')

        Returns:
            ImageVariant instance or None if creation failed
        """
        if size_name not in cls.VARIANT_SIZES:
            logger.error(f"Unknown variant size: {size_name}")
            return None

        # Check if variant already exists
        existing_variant = ImageVariant.objects.filter(
            parent_image=media_image, size_name=size_name
        ).first()

        if existing_variant:
            logger.info(
                f"Variant {size_name} already exists for MediaImage {media_image.id}"
            )
            return existing_variant

        try:
            # Create the variant image
            variant_file = ImageProcessor.create_variant(
                media_image.image, size_name, output_format="JPEG"
            )

            # Get variant dimensions
            target_size = cls.VARIANT_SIZES[size_name]

            # Create ImageVariant instance
            variant = ImageVariant(
                parent_image=media_image,
                size_name=size_name,
                width=target_size[0],
                height=target_size[1],
                file_size=len(variant_file.read()),
            )

            # Reset file pointer
            variant_file.seek(0)

            # Generate filename
            original_name = media_image.image.name.split("/")[-1]
            name_parts = original_name.rsplit(".", 1)
            if len(name_parts) == 2:
                variant_filename = f"{name_parts[0]}_{size_name}.{name_parts[1]}"
            else:
                variant_filename = f"{original_name}_{size_name}.jpg"

            # Save the variant
            variant.image_file.save(variant_filename, variant_file, save=False)
            variant.save()

            logger.info(f"Created variant {size_name} for MediaImage {media_image.id}")
            return variant

        except Exception as e:
            logger.error(
                f"Error creating variant {size_name} for MediaImage {media_image.id}: {e}"
            )
            return None

    @classmethod
    def get_variant_url(cls, media_image: MediaImage, size_name: str) -> Optional[str]:
        """
        Get URL for a specific variant, creating it on-demand if needed.

        Args:
            media_image: MediaImage instance
            size_name: Name of the variant size

        Returns:
            URL string or None if variant cannot be created/retrieved
        """
        if size_name == "original":
            return media_image.url

        # Try to get existing variant
        try:
            variant = ImageVariant.objects.get(
                parent_image=media_image, size_name=size_name
            )
            return variant.url
        except ImageVariant.DoesNotExist:
            pass

        # Create variant on-demand if auto-generation is enabled
        auto_generate = getattr(settings, "MEDIA_ENHANCEMENT", {}).get(
            "AUTO_GENERATE_VARIANTS", True
        )
        if auto_generate:
            variant = cls.create_variant(media_image, size_name)
            if variant:
                return variant.url

        # Return original as fallback
        logger.warning(
            f"Could not get/create variant {size_name} for MediaImage {media_image.id}, returning original"
        )
        return media_image.url

    @classmethod
    def get_all_variant_urls(cls, media_image: MediaImage) -> Dict[str, str]:
        """
        Get URLs for all variants of a MediaImage.

        Args:
            media_image: MediaImage instance

        Returns:
            Dict mapping size names to URLs
        """
        urls = {"original": media_image.url}

        # Get existing variants
        variants = ImageVariant.objects.filter(parent_image=media_image)
        for variant in variants:
            urls[variant.size_name] = variant.url

        # Create missing variants if auto-generation is enabled
        auto_generate = getattr(settings, "MEDIA_ENHANCEMENT", {}).get(
            "AUTO_GENERATE_VARIANTS", True
        )
        if auto_generate:
            for size_name in cls.VARIANT_SIZES.keys():
                if size_name not in urls:
                    variant_url = cls.get_variant_url(media_image, size_name)
                    if variant_url:
                        urls[size_name] = variant_url

        return urls

    @classmethod
    def delete_variant(cls, media_image: MediaImage, size_name: str) -> bool:
        """
        Delete a specific variant.

        Args:
            media_image: MediaImage instance
            size_name: Name of the variant size to delete

        Returns:
            bool: True if variant was deleted, False otherwise
        """
        try:
            variant = ImageVariant.objects.get(
                parent_image=media_image, size_name=size_name
            )

            # Delete the file from storage
            if variant.image_file:
                try:
                    default_storage.delete(variant.image_file.name)
                except Exception as e:
                    logger.warning(
                        f"Could not delete variant file {variant.image_file.name}: {e}"
                    )

            # Delete the database record
            variant.delete()

            # Update parent image metadata
            remaining_variants = ImageVariant.objects.filter(parent_image=media_image)
            media_image.has_variants = remaining_variants.exists()
            media_image.variant_sizes = list(
                remaining_variants.values_list("size_name", flat=True)
            )
            media_image.save(update_fields=["has_variants", "variant_sizes"])

            logger.info(f"Deleted variant {size_name} for MediaImage {media_image.id}")
            return True

        except ImageVariant.DoesNotExist:
            logger.warning(
                f"Variant {size_name} does not exist for MediaImage {media_image.id}"
            )
            return False
        except Exception as e:
            logger.error(
                f"Error deleting variant {size_name} for MediaImage {media_image.id}: {e}"
            )
            return False

    @classmethod
    def delete_all_variants(cls, media_image: MediaImage) -> int:
        """
        Delete all variants for a MediaImage.

        Args:
            media_image: MediaImage instance

        Returns:
            int: Number of variants deleted
        """
        variants = ImageVariant.objects.filter(parent_image=media_image)
        deleted_count = 0

        for variant in variants:
            # Delete the file from storage
            if variant.image_file:
                try:
                    default_storage.delete(variant.image_file.name)
                except Exception as e:
                    logger.warning(
                        f"Could not delete variant file {variant.image_file.name}: {e}"
                    )

            deleted_count += 1

        # Delete all database records
        variants.delete()

        # Update parent image metadata
        media_image.has_variants = False
        media_image.variant_sizes = []
        media_image.save(update_fields=["has_variants", "variant_sizes"])

        logger.info(f"Deleted {deleted_count} variants for MediaImage {media_image.id}")
        return deleted_count

    @classmethod
    def regenerate_variants(
        cls, media_image: MediaImage, size_names: Optional[List[str]] = None, user=None
    ) -> Dict[str, ImageVariant]:
        """
        Regenerate variants for a MediaImage.

        Args:
            media_image: MediaImage instance
            size_names: List of size names to regenerate, or None for all sizes
            user: User regenerating variants (for notifications)

        Returns:
            Dict mapping size names to new ImageVariant instances
        """
        if size_names is None:
            size_names = list(cls.VARIANT_SIZES.keys())

        logger.info(
            f"Regenerating {len(size_names)} variants for MediaImage {media_image.id}"
        )

        regenerated = {}

        try:
            with transaction.atomic():
                for size_name in size_names:
                    # Delete existing variant if it exists
                    cls.delete_variant(media_image, size_name)

                    # Create new variant
                    variant = cls.create_variant(media_image, size_name)
                    if variant:
                        regenerated[size_name] = variant

                # Update parent image metadata after all variants are regenerated
                all_variants = ImageVariant.objects.filter(parent_image=media_image)
                media_image.has_variants = all_variants.exists()
                media_image.variant_sizes = list(
                    all_variants.values_list("size_name", flat=True)
                )
                media_image.save(update_fields=["has_variants", "variant_sizes"])

        except Exception as e:
            logger.error(
                f"Error regenerating variants for MediaImage {media_image.id}: {e}"
            )

            # Send error notification
            if user:
                cls._send_notification(
                    user=user,
                    title="Variant Regeneration Failed",
                    message=f"Failed to regenerate image variants: {str(e)}",
                    notification_type="system",
                )

            raise

        logger.info(
            f"Successfully regenerated {len(regenerated)} variants for MediaImage {media_image.id}"
        )

        # Send success notification
        if user:
            cls._send_notification(
                user=user,
                title="Variants Regenerated",
                message=f"Successfully regenerated {len(regenerated)} image variants.",
                notification_type="system",
            )

        return regenerated

    @classmethod
    def validate_variants(cls, media_image: MediaImage) -> Dict[str, bool]:
        """
        Validate that all variants exist and are accessible.

        Args:
            media_image: MediaImage instance

        Returns:
            Dict mapping size names to validation status
        """
        validation_results = {}

        variants = ImageVariant.objects.filter(parent_image=media_image)

        for variant in variants:
            try:
                # Check if file exists in storage
                exists = default_storage.exists(variant.image_file.name)
                validation_results[variant.size_name] = exists

                if not exists:
                    logger.warning(f"Variant file missing: {variant.image_file.name}")

            except Exception as e:
                logger.error(f"Error validating variant {variant.size_name}: {e}")
                validation_results[variant.size_name] = False

        return validation_results

    @classmethod
    def get_variant_info(cls, media_image: MediaImage) -> Dict[str, Dict]:
        """
        Get detailed information about all variants.

        Args:
            media_image: MediaImage instance

        Returns:
            Dict with variant information
        """
        info = {
            "original": {
                "url": media_image.url,
                "width": media_image.width,
                "height": media_image.height,
                "file_size": media_image.file_size,
                "exists": (
                    default_storage.exists(media_image.image.name)
                    if media_image.image
                    else False
                ),
            }
        }

        variants = ImageVariant.objects.filter(parent_image=media_image)

        for variant in variants:
            info[variant.size_name] = {
                "url": variant.url,
                "width": variant.width,
                "height": variant.height,
                "file_size": variant.file_size,
                "exists": (
                    default_storage.exists(variant.image_file.name)
                    if variant.image_file
                    else False
                ),
                "created_at": variant.created_at,
            }

        return info
