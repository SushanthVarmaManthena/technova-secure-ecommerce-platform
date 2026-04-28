"""
Media service for TechNova e-commerce platform.

This module provides business logic for media asset management including
file and image upload handling with enhanced variant support and validation.
"""

import logging
import magic
from typing import List, Dict, Optional
from django.conf import settings
from django.db.models import QuerySet
from django.db import transaction
from django.contrib.auth import get_user_model
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import MediaFile, MediaImage
from ..utils import ImageProcessor
from .variant_service import ImageVariantService
from config.utils import (
    set_upload_context,
    clear_upload_context,
    normalize_content_type,
)
from ..storage import MediaStorageManager

logger = logging.getLogger(__name__)
User = get_user_model()


class MediaValidationService:
    """
    Service for validating media files and images before processing.
    """

    # Get settings or use defaults
    MEDIA_SETTINGS = getattr(settings, "MEDIA_ENHANCEMENT", {})
    ALLOWED_EXTENSIONS = MEDIA_SETTINGS.get(
        "ALLOWED_EXTENSIONS", [".jpg", ".jpeg", ".png", ".webp", ".gif"]
    )
    MAX_FILE_SIZE = MEDIA_SETTINGS.get("MAX_IMAGE_SIZE", 10 * 1024 * 1024)  # 10MB
    MAX_DIMENSIONS = MEDIA_SETTINGS.get("MAX_IMAGE_DIMENSIONS", (4000, 4000))
    SCAN_UPLOADS = MEDIA_SETTINGS.get("SCAN_UPLOADS", True)

    @classmethod
    def validate_file_upload(cls, file_obj) -> Dict[str, any]:
        """
        Comprehensive validation of uploaded file.

        Args:
            file_obj: Django uploaded file object

        Returns:
            Dict with validation results and metadata
        """
        result = {"is_valid": True, "errors": [], "warnings": [], "metadata": {}}

        try:
            # Basic file checks
            if not file_obj:
                result["is_valid"] = False
                result["errors"].append("No file provided")
                return result

            # File size validation
            if hasattr(file_obj, "size") and file_obj.size > cls.MAX_FILE_SIZE:
                result["is_valid"] = False
                result["errors"].append(
                    f"File size ({file_obj.size} bytes) exceeds maximum allowed size ({cls.MAX_FILE_SIZE} bytes)"
                )

            # File extension validation
            filename = getattr(file_obj, "name", "")
            if filename:
                extension = (
                    "." + filename.split(".")[-1].lower() if "." in filename else ""
                )
                if extension not in cls.ALLOWED_EXTENSIONS:
                    result["is_valid"] = False
                    result["errors"].append(
                        f"File extension '{extension}' is not allowed. Allowed extensions: {cls.ALLOWED_EXTENSIONS}"
                    )

            # Content type validation using python-magic
            if cls.SCAN_UPLOADS:
                content_validation = cls._validate_file_content(file_obj)
                result["metadata"].update(content_validation["metadata"])
                if not content_validation["is_valid"]:
                    result["is_valid"] = False
                    result["errors"].extend(content_validation["errors"])

            # Image-specific validation
            if cls._is_image_file(filename):
                image_validation = cls._validate_image_file(file_obj)
                result["metadata"].update(image_validation["metadata"])
                if not image_validation["is_valid"]:
                    result["is_valid"] = False
                    result["errors"].extend(image_validation["errors"])
                result["warnings"].extend(image_validation.get("warnings", []))

        except Exception as e:
            logger.error(f"Error during file validation: {e}")
            result["is_valid"] = False
            result["errors"].append(f"Validation error: {str(e)}")

        return result

    @classmethod
    def _validate_file_content(cls, file_obj) -> Dict[str, any]:
        """Validate file content using python-magic."""
        result = {"is_valid": True, "errors": [], "metadata": {}}

        try:
            # Read file content for analysis
            file_obj.seek(0)
            file_content = file_obj.read(1024)  # Read first 1KB for magic detection
            file_obj.seek(0)

            # Detect MIME type
            mime_type = magic.from_buffer(file_content, mime=True)
            result["metadata"]["detected_mime_type"] = mime_type

            # Check if detected type matches expected image types
            filename = getattr(file_obj, "name", "")
            if cls._is_image_file(filename):
                if not mime_type.startswith("image/"):
                    result["is_valid"] = False
                    result["errors"].append(
                        f"File appears to be {mime_type}, not an image"
                    )

            # Basic malicious content detection
            if cls._scan_for_suspicious_content(file_content):
                # Quarantine the file if enabled
                quarantine_enabled = cls.MEDIA_SETTINGS.get(
                    "QUARANTINE_SUSPICIOUS", True
                )
                if quarantine_enabled:
                    quarantine_id = cls.quarantine_suspicious_file(
                        file_obj, "Suspicious content detected"
                    )
                    result["metadata"]["quarantine_id"] = quarantine_id

                result["is_valid"] = False
                result["errors"].append(
                    "File contains suspicious content and has been quarantined"
                )

        except Exception as e:
            logger.warning(f"Could not validate file content: {e}")
            # Don't fail validation if magic detection fails
            result["metadata"]["content_validation_error"] = str(e)

        return result

    @classmethod
    def _validate_image_file(cls, file_obj) -> Dict[str, any]:
        """Validate image-specific properties."""
        result = {"is_valid": True, "errors": [], "warnings": [], "metadata": {}}

        try:
            # Validate image using ImageProcessor
            if not ImageProcessor.validate_image(file_obj):
                result["is_valid"] = False
                result["errors"].append("Invalid or corrupted image file")
                return result

            # Get image metadata
            image_info = ImageProcessor.get_image_info(file_obj)
            result["metadata"].update(image_info)

            # Dimension validation
            width = image_info.get("width", 0)
            height = image_info.get("height", 0)

            if width > cls.MAX_DIMENSIONS[0] or height > cls.MAX_DIMENSIONS[1]:
                result["warnings"].append(
                    f"Image dimensions ({width}x{height}) are very large. Consider resizing for better performance."
                )

            if width < 50 or height < 50:
                result["warnings"].append(
                    "Image dimensions are very small. Quality may be poor when generating variants."
                )

        except Exception as e:
            logger.error(f"Error validating image: {e}")
            result["is_valid"] = False
            result["errors"].append(f"Image validation error: {str(e)}")

        return result

    @classmethod
    def _is_image_file(cls, filename: str) -> bool:
        """Check if filename indicates an image file."""
        if not filename:
            return False
        extension = "." + filename.split(".")[-1].lower() if "." in filename else ""
        image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
        return extension in image_extensions

    @classmethod
    def _scan_for_suspicious_content(cls, content: bytes) -> bool:
        """Basic scan for suspicious content patterns."""
        # Simple checks for common malicious patterns
        suspicious_patterns = [
            b"<script",
            b"javascript:",
            b"<?php",
            b"<%",
            b"eval(",
            b"<iframe",
            b"<object",
            b"<embed",
        ]

        content_lower = content.lower()
        for pattern in suspicious_patterns:
            if pattern in content_lower:
                logger.warning(f"Suspicious content pattern detected: {pattern}")
                return True

        # Check for executable file signatures
        executable_signatures = [
            b"\x4d\x5a",  # PE executable (Windows)
            b"\x7f\x45\x4c\x46",  # ELF executable (Linux)
            b"\xfe\xed\xfa\xce",  # Mach-O executable (macOS)
            b"\xca\xfe\xba\xbe",  # Java class file
        ]

        for signature in executable_signatures:
            if content.startswith(signature):
                logger.warning(f"Executable file signature detected")
                return True

        return False

    @classmethod
    def quarantine_suspicious_file(cls, file_obj, reason: str) -> str:
        """
        Quarantine a suspicious file and log the security event.

        Args:
            file_obj: The suspicious file object
            reason: Reason for quarantine

        Returns:
            str: Quarantine ID for tracking
        """
        import uuid
        import os
        from django.conf import settings

        quarantine_id = str(uuid.uuid4())

        # Create quarantine directory if it doesn't exist
        quarantine_dir = os.path.join(settings.MEDIA_ROOT, "quarantine")
        os.makedirs(quarantine_dir, exist_ok=True)

        # Save file to quarantine with unique name
        quarantine_filename = f"{quarantine_id}_{getattr(file_obj, 'name', 'unknown')}"
        quarantine_path = os.path.join(quarantine_dir, quarantine_filename)

        try:
            file_obj.seek(0)
            with open(quarantine_path, "wb") as qf:
                for chunk in file_obj.chunks():
                    qf.write(chunk)

            # Log security event
            logger.error(
                f"SECURITY: File quarantined - ID: {quarantine_id}, "
                f"Reason: {reason}, Original: {getattr(file_obj, 'name', 'unknown')}"
            )

            # You could also send alerts, update security databases, etc.

        except Exception as e:
            logger.error(f"Failed to quarantine file: {e}")

        return quarantine_id


class MediaService:
    """
    Enhanced service for managing media library assets with variant support.

    Provides methods for creating, retrieving, updating, and deleting
    MediaFile and MediaImage records with automatic variant generation.
    """

    @staticmethod
    def _send_notification(
        user, title: str, message: str, notification_type: str = "system"
    ):
        """
        Send a notification to a user about media operations.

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
            logger.warning(f"Failed to send notification: {e}")

    # ==================== MediaFile Methods ====================

    @staticmethod
    @log_service_call
    def create_file(data: dict, user=None):
        """
        Create a new media file record with validation.

        Args:
            data (dict): File data containing the 'file' field and optional
                         title, description, content_type, and size fields
            user: User creating the file (for notifications)

        Returns:
            MediaFile: Created media file instance

        Raises:
            ValueError: If file validation fails
        """
        file_title = data.get("title", "Untitled File")
        logger.info(f"Creating media file: {file_title}")

        # Validate file
        file_obj = data.get("file")
        if file_obj:
            validation_result = MediaValidationService.validate_file_upload(file_obj)
            if not validation_result["is_valid"]:
                error_msg = "; ".join(validation_result["errors"])
                logger.error(f"File validation failed for '{file_title}': {error_msg}")

                # Send failure notification
                if user:
                    MediaService._send_notification(
                        user=user,
                        title="File Upload Failed",
                        message=f"Failed to upload '{file_title}': {error_msg}",
                        notification_type="system",
                    )

                raise ValueError(f"File validation failed: {error_msg}")

        try:
            media_file = MediaFile.objects.create(
                file=data["file"],
                title=file_title,
                description=data.get("description", ""),
                content_type=data.get("content_type", ""),
                size=data.get("size"),
            )

            logger.info(
                f"Successfully created media file: {media_file.id} - '{file_title}'"
            )

            # Send success notification
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Uploaded Successfully",
                    message=f"File '{file_title}' has been uploaded successfully.",
                    notification_type="system",
                )

            return media_file

        except Exception as e:
            logger.error(f"Failed to create media file '{file_title}': {e}")

            # Send failure notification
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Upload Error",
                    message=f"An error occurred while uploading '{file_title}': {str(e)}",
                    notification_type="system",
                )

            raise

    @staticmethod
    @log_service_call
    def create_files_bulk(files_data: List[dict], user=None) -> List[MediaFile]:
        """
        Create multiple media files in bulk.

        Args:
            files_data: List of file data dictionaries
            user: User creating the files (for notifications)

        Returns:
            List[MediaFile]: Created media file instances
        """
        total_files = len(files_data)
        logger.info(f"Creating {total_files} media files in bulk")

        created_files = []
        failed_files = []

        with transaction.atomic():
            for i, file_data in enumerate(files_data, 1):
                try:
                    media_file = MediaService.create_file(
                        file_data, user=None
                    )  # Don't send individual notifications
                    created_files.append(media_file)
                    logger.debug(f"Bulk file creation progress: {i}/{total_files}")
                except Exception as e:
                    file_title = file_data.get("title", f"File {i}")
                    failed_files.append({"title": file_title, "error": str(e)})
                    logger.error(f"Error creating file '{file_title}' in bulk: {e}")

        success_count = len(created_files)
        failure_count = len(failed_files)

        logger.info(
            f"Bulk file creation completed: {success_count} successful, {failure_count} failed"
        )

        # Send summary notification
        if user:
            if failure_count == 0:
                MediaService._send_notification(
                    user=user,
                    title="Bulk File Upload Completed",
                    message=f"Successfully uploaded {success_count} files.",
                    notification_type="system",
                )
            else:
                MediaService._send_notification(
                    user=user,
                    title="Bulk File Upload Completed with Errors",
                    message=f"Uploaded {success_count} files successfully, {failure_count} failed.",
                    notification_type="system",
                )

        return created_files

    @staticmethod
    @log_service_call
    def get_file_by_id(file_id: str):
        """
        Get a media file by its ID.

        Args:
            file_id (str): UUID of the file

        Returns:
            MediaFile: File instance

        Raises:
            NotFoundError: If file not found
        """
        logger.debug(f"Getting media file by ID: {file_id}")
        try:
            return MediaFile.objects.get(id=file_id)
        except MediaFile.DoesNotExist:
            raise NotFoundError(
                message="Media file not found", details={"file_id": file_id}
            )

    @staticmethod
    @log_service_call
    def get_all_files() -> QuerySet:
        """
        Get all media files.

        Returns:
            QuerySet: All MediaFile instances
        """
        logger.debug("Getting all media files")
        return MediaFile.objects.all().order_by("-created_at")

    @staticmethod
    @log_service_call
    def update_file(file_id: str, data: dict, user=None):
        """
        Update an existing media file.

        Args:
            file_id (str): UUID of the file to update
            data (dict): Updated file data
            user: User updating the file (for notifications)

        Returns:
            MediaFile: Updated file instance

        Raises:
            MediaFile.DoesNotExist: If file not found
        """
        logger.info(f"Updating media file: {file_id}")

        try:
            media_file = MediaFile.objects.get(id=file_id)
            original_title = media_file.title

            # Update fields
            allowed_fields = ["file", "title", "description", "content_type", "size"]
            updated_fields = []

            for field in allowed_fields:
                if field in data:
                    old_value = getattr(media_file, field)
                    new_value = data[field]
                    if old_value != new_value:
                        setattr(media_file, field, new_value)
                        updated_fields.append(field)

            media_file.save()

            logger.info(
                f"Successfully updated media file: {media_file.id} - '{media_file.title}' (fields: {updated_fields})"
            )

            # Send notification
            if user and updated_fields:
                MediaService._send_notification(
                    user=user,
                    title="File Updated",
                    message=f"File '{media_file.title}' has been updated successfully.",
                    notification_type="system",
                )

            return media_file

        except MediaFile.DoesNotExist:
            logger.error(f"Media file not found for update: {file_id}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Update Failed",
                    message="The file you tried to update could not be found.",
                    notification_type="system",
                )
            raise NotFoundError(
                message="Media file not found", details={"file_id": file_id}
            )
        except Exception as e:
            logger.error(f"Failed to update media file {file_id}: {e}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Update Error",
                    message=f"An error occurred while updating the file: {str(e)}",
                    notification_type="system",
                )
            raise

    @staticmethod
    @log_service_call
    def delete_file(file_id: str, user=None) -> bool:
        """
        Delete a media file.

        Args:
            file_id (str): UUID of the file to delete
            user: User deleting the file (for notifications)

        Returns:
            bool: True if deleted successfully

        Raises:
            MediaFile.DoesNotExist: If file not found
        """
        logger.info(f"Deleting media file: {file_id}")

        try:
            media_file = MediaFile.objects.get(id=file_id)
            file_title = media_file.title
            file_name = media_file.file.name if media_file.file else "Unknown"

            # Delete the actual file
            if media_file.file:
                try:
                    media_file.file.delete()
                    logger.debug(f"Deleted file from storage: {file_name}")
                except Exception as e:
                    logger.warning(f"Failed to delete file from storage: {e}")

            media_file.delete()

            logger.info(f"Successfully deleted media file: {file_id} - '{file_title}'")

            # Send notification
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Deleted",
                    message=f"File '{file_title}' has been deleted successfully.",
                    notification_type="system",
                )

            return True

        except MediaFile.DoesNotExist:
            logger.error(f"Media file not found for deletion: {file_id}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Deletion Failed",
                    message="The file you tried to delete could not be found.",
                    notification_type="system",
                )
            raise
        except Exception as e:
            logger.error(f"Failed to delete media file {file_id}: {e}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="File Deletion Error",
                    message=f"An error occurred while deleting the file: {str(e)}",
                    notification_type="system",
                )
            raise

    # ==================== MediaImage Methods ====================

    @staticmethod
    @log_service_call
    def create_image(
        data: dict, generate_variants: bool = True, content_type: str = None, user=None
    ):
        """
        Create a new media image record with automatic variant generation.

        Args:
            data (dict): Image data containing the 'image' field and optional
                         alt_text and title fields
            generate_variants (bool): Whether to automatically generate variants
            content_type (str): Content type for organizing uploads ('products', 'blogs', etc.)
            user: User creating the image (for notifications)

        Returns:
            MediaImage: Created media image instance

        Raises:
            ValueError: If image validation fails
        """
        image_title = data.get("title", "Untitled Image")
        logger.info(f"Creating media image: {image_title}")

        # Validate image
        image_obj = data.get("image")
        if image_obj:
            validation_result = MediaValidationService.validate_file_upload(image_obj)
            if not validation_result["is_valid"]:
                error_msg = "; ".join(validation_result["errors"])
                logger.error(
                    f"Image validation failed for '{image_title}': {error_msg}"
                )

                # Send failure notification
                if user:
                    MediaService._send_notification(
                        user=user,
                        title="Image Upload Failed",
                        message=f"Failed to upload image '{image_title}': {error_msg}",
                        notification_type="system",
                    )

                raise ValueError(f"Image validation failed: {error_msg}")

            # Extract metadata from validation
            metadata = validation_result.get("metadata", {})
        else:
            metadata = {}

        try:
            # Set upload context if provided
            if content_type:
                set_upload_context(normalize_content_type(content_type))

            with transaction.atomic():
                media_image = MediaImage.objects.create(
                    image=data["image"],
                    alt_text=data.get("alt_text", ""),
                    title=image_title,
                    file_size=metadata.get("file_size"),
                    width=metadata.get("width"),
                    height=metadata.get("height"),
                    mime_type=metadata.get("detected_mime_type", ""),
                )

                # Generate variants if requested and auto-generation is enabled
                auto_generate = getattr(settings, "MEDIA_ENHANCEMENT", {}).get(
                    "AUTO_GENERATE_VARIANTS", True
                )
                variants_created = 0

                if generate_variants and auto_generate:
                    try:
                        variants = ImageVariantService.create_all_variants(media_image)
                        variants_created = len(variants)
                        logger.info(
                            f"Generated {variants_created} variants for image {media_image.id}"
                        )
                    except Exception as e:
                        logger.error(
                            f"Error generating variants for image {media_image.id}: {e}"
                        )
                        # Don't fail the image creation if variant generation fails

            logger.info(
                f"Successfully created media image: {media_image.id} - '{image_title}' with {variants_created} variants"
            )

            # Send success notification
            if user:
                variant_msg = (
                    f" with {variants_created} variants" if variants_created > 0 else ""
                )
                MediaService._send_notification(
                    user=user,
                    title="Image Uploaded Successfully",
                    message=f"Image '{image_title}' has been uploaded successfully{variant_msg}.",
                    notification_type="system",
                )

            return media_image

        except Exception as e:
            logger.error(f"Failed to create media image '{image_title}': {e}")

            # Send failure notification
            if user:
                MediaService._send_notification(
                    user=user,
                    title="Image Upload Error",
                    message=f"An error occurred while uploading image '{image_title}': {str(e)}",
                    notification_type="system",
                )

            raise

        finally:
            # Always clear the upload context
            clear_upload_context()

    @staticmethod
    @log_service_call
    def create_images_bulk(
        images_data: List[dict],
        generate_variants: bool = True,
        content_type: str = None,
        user=None,
    ) -> List[MediaImage]:
        """
        Create multiple media images in bulk.

        Args:
            images_data: List of image data dictionaries
            generate_variants: Whether to automatically generate variants
            content_type: Content type for organizing uploads ('products', 'blogs', etc.)
            user: User creating the images (for notifications)

        Returns:
            List[MediaImage]: Created media image instances
        """
        total_images = len(images_data)
        logger.info(f"Creating {total_images} media images in bulk")

        created_images = []
        failed_images = []
        total_variants = 0

        for i, image_data in enumerate(images_data, 1):
            try:
                media_image = MediaService.create_image(
                    image_data, generate_variants, content_type, user=None
                )  # Don't send individual notifications
                created_images.append(media_image)

                # Count variants
                if media_image.has_variants:
                    total_variants += len(media_image.variant_sizes)

                logger.debug(f"Bulk image creation progress: {i}/{total_images}")
            except Exception as e:
                image_title = image_data.get("title", f"Image {i}")
                failed_images.append({"title": image_title, "error": str(e)})
                logger.error(f"Error creating image '{image_title}' in bulk: {e}")

        success_count = len(created_images)
        failure_count = len(failed_images)

        logger.info(
            f"Bulk image creation completed: {success_count} successful, {failure_count} failed, {total_variants} variants generated"
        )

        # Send summary notification
        if user:
            if failure_count == 0:
                variant_msg = (
                    f" with {total_variants} variants" if total_variants > 0 else ""
                )
                MediaService._send_notification(
                    user=user,
                    title="Bulk Image Upload Completed",
                    message=f"Successfully uploaded {success_count} images{variant_msg}.",
                    notification_type="system",
                )
            else:
                MediaService._send_notification(
                    user=user,
                    title="Bulk Image Upload Completed with Errors",
                    message=f"Uploaded {success_count} images successfully, {failure_count} failed. Generated {total_variants} variants.",
                    notification_type="system",
                )

        return created_images

    @staticmethod
    @log_service_call
    def get_image_by_id(image_id: str):
        """
        Get a media image by its ID.

        Args:
            image_id (str): UUID of the image

        Returns:
            MediaImage: Image instance

        Raises:
            NotFoundError: If image not found
        """
        logger.debug(f"Getting media image by ID: {image_id}")
        try:
            return MediaImage.objects.get(id=image_id)
        except MediaImage.DoesNotExist:
            raise NotFoundError(
                message="Media image not found", details={"image_id": image_id}
            )

    @staticmethod
    @log_service_call
    def get_all_images() -> QuerySet:
        """
        Get all media images.

        Returns:
            QuerySet: All MediaImage instances
        """
        logger.debug("Getting all media images")
        return MediaImage.objects.all().order_by("-created_at")

    @staticmethod
    @log_service_call
    def update_image(image_id: str, data: dict, user=None):
        """
        Update an existing media image.

        Args:
            image_id (str): UUID of the image to update
            data (dict): Updated image data
            user: User updating the image (for notifications)

        Returns:
            MediaImage: Updated image instance

        Raises:
            MediaImage.DoesNotExist: If image not found
        """
        logger.info(f"Updating media image: {image_id}")

        try:
            media_image = MediaImage.objects.get(id=image_id)
            original_title = media_image.title

            # Update fields
            allowed_fields = [
                "image",
                "alt_text",
                "title",
                "file_size",
                "width",
                "height",
                "mime_type",
            ]
            updated_fields = []

            for field in allowed_fields:
                if field in data:
                    old_value = getattr(media_image, field)
                    new_value = data[field]
                    if old_value != new_value:
                        setattr(media_image, field, new_value)
                        updated_fields.append(field)

            media_image.save()

            logger.info(
                f"Successfully updated media image: {media_image.id} - '{media_image.title}' (fields: {updated_fields})"
            )

            # Send notification
            if user and updated_fields:
                MediaService._send_notification(
                    user=user,
                    title="Image Updated",
                    message=f"Image '{media_image.title}' has been updated successfully.",
                    notification_type="system",
                )

            return media_image

        except MediaImage.DoesNotExist:
            logger.error(f"Media image not found for update: {image_id}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="Image Update Failed",
                    message="The image you tried to update could not be found.",
                    notification_type="system",
                )
            raise NotFoundError(
                message="Media image not found", details={"image_id": image_id}
            )
        except Exception as e:
            logger.error(f"Failed to update media image {image_id}: {e}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="Image Update Error",
                    message=f"An error occurred while updating the image: {str(e)}",
                    notification_type="system",
                )
            raise

    @staticmethod
    @log_service_call
    def delete_image(image_id: str, user=None) -> bool:
        """
        Delete a media image and all its variants.

        Args:
            image_id (str): UUID of the image to delete
            user: User deleting the image (for notifications)

        Returns:
            bool: True if deleted successfully

        Raises:
            MediaImage.DoesNotExist: If image not found
        """
        logger.info(f"Deleting media image: {image_id}")

        try:
            media_image = MediaImage.objects.get(id=image_id)
            image_title = media_image.title
            image_name = media_image.image.name if media_image.image else "Unknown"
            variant_count = (
                len(media_image.variant_sizes) if media_image.has_variants else 0
            )

            with transaction.atomic():
                # Delete all variants first
                deleted_variants = ImageVariantService.delete_all_variants(media_image)
                logger.debug(
                    f"Deleted {deleted_variants} variants for image {image_id}"
                )

                # Delete the actual image
                if media_image.image:
                    try:
                        media_image.image.delete()
                        logger.debug(f"Deleted image file from storage: {image_name}")
                    except Exception as e:
                        logger.warning(f"Failed to delete image file from storage: {e}")

                media_image.delete()

            logger.info(
                f"Successfully deleted media image: {image_id} - '{image_title}' with {deleted_variants} variants"
            )

            # Send notification
            if user:
                variant_msg = (
                    f" and {deleted_variants} variants" if deleted_variants > 0 else ""
                )
                MediaService._send_notification(
                    user=user,
                    title="Image Deleted",
                    message=f"Image '{image_title}' has been deleted successfully{variant_msg}.",
                    notification_type="system",
                )

            return True

        except MediaImage.DoesNotExist:
            logger.error(f"Media image not found for deletion: {image_id}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="Image Deletion Failed",
                    message="The image you tried to delete could not be found.",
                    notification_type="system",
                )
            raise
        except Exception as e:
            logger.error(f"Failed to delete media image {image_id}: {e}")
            if user:
                MediaService._send_notification(
                    user=user,
                    title="Image Deletion Error",
                    message=f"An error occurred while deleting the image: {str(e)}",
                    notification_type="system",
                )
            raise

    # ==================== Utility Methods ====================

    @staticmethod
    @log_service_call
    def cleanup_orphaned_files(dry_run: bool = False) -> Dict[str, int]:
        """
        Clean up orphaned files in media storage.

        Args:
            dry_run: If True, only report what would be cleaned up

        Returns:
            Dict with cleanup statistics
        """
        logger.info(f"Starting orphaned file cleanup (dry_run={dry_run})")

        storage_manager = MediaStorageManager()
        stats = storage_manager.cleanup_orphaned_files(dry_run=dry_run)

        logger.info(f"Orphaned file cleanup completed: {stats}")
        return stats

    @staticmethod
    @log_service_call
    def get_media_statistics() -> Dict[str, any]:
        """
        Get comprehensive media library statistics.

        Returns:
            Dict with media statistics
        """
        storage_manager = MediaStorageManager()
        return storage_manager.get_storage_statistics()
