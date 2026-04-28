"""
Storage utilities for TechNova media library.

This module provides utilities for file organization, cleanup, and management
of media files and their variants.
"""

import os
import logging
from typing import List, Dict, Set
from pathlib import Path
from django.conf import settings
from django.core.files.storage import default_storage
from django.db.models import Q
from .models import MediaImage, MediaFile, ImageVariant

logger = logging.getLogger(__name__)


class MediaStorageManager:
    """
    Manages media file storage operations including cleanup and organization.
    """

    def __init__(self):
        self.media_root = Path(settings.MEDIA_ROOT)
        self.uploads_dir = self.media_root / "uploads"

    def get_orphaned_files(self) -> List[str]:
        """
        Find files in storage that don't have corresponding database records.

        Returns:
            List[str]: List of orphaned file paths relative to MEDIA_ROOT
        """
        orphaned_files = []

        if not self.uploads_dir.exists():
            return orphaned_files

        # Get all files in uploads directory
        all_files = set()
        for root, dirs, files in os.walk(self.uploads_dir):
            for file in files:
                file_path = Path(root) / file
                rel_path = file_path.relative_to(self.media_root)
                all_files.add(str(rel_path))

        # Get all files referenced in database
        db_files = set()

        # MediaImage files
        for media_image in MediaImage.objects.all():
            if media_image.image:
                db_files.add(media_image.image.name)

        # MediaFile files
        for media_file in MediaFile.objects.all():
            if media_file.file:
                db_files.add(media_file.file.name)

        # ImageVariant files
        for variant in ImageVariant.objects.all():
            if variant.image_file:
                db_files.add(variant.image_file.name)

        # Find orphaned files
        orphaned_files = list(all_files - db_files)

        logger.info(f"Found {len(orphaned_files)} orphaned files")
        return orphaned_files

    def cleanup_orphaned_files(self, dry_run: bool = False) -> Dict[str, int]:
        """
        Remove orphaned files from storage and clean up empty directories.

        Args:
            dry_run: If True, only report what would be deleted without actually deleting

        Returns:
            Dict with cleanup statistics
        """
        orphaned_files = self.get_orphaned_files()

        stats = {
            "files_found": len(orphaned_files),
            "files_deleted": 0,
            "bytes_freed": 0,
            "directories_removed": 0,
            "errors": 0,
        }

        for file_path in orphaned_files:
            try:
                full_path = self.media_root / file_path

                if full_path.exists():
                    file_size = full_path.stat().st_size
                    stats["bytes_freed"] += file_size

                    if not dry_run:
                        full_path.unlink()
                        logger.info(f"Deleted orphaned file: {file_path}")

                    stats["files_deleted"] += 1

            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                stats["errors"] += 1

        # Clean up empty directories
        if not dry_run:
            dirs_removed = self._cleanup_empty_directories()
            stats["directories_removed"] = dirs_removed
        else:
            # For dry run, count empty directories that would be removed
            stats["directories_removed"] = self._count_empty_directories()

        logger.info(f"Cleanup completed: {stats}")
        return stats

    def _cleanup_empty_directories(self) -> int:
        """
        Remove empty directories in the uploads folder.

        Returns:
            int: Number of directories removed
        """
        removed_count = 0

        if not self.uploads_dir.exists():
            return removed_count

        # Walk the directory tree from bottom to top to handle nested empty directories
        for root, dirs, files in os.walk(self.uploads_dir, topdown=False):
            for dir_name in dirs:
                dir_path = Path(root) / dir_name
                try:
                    if dir_path.exists() and self._is_directory_empty(dir_path):
                        dir_path.rmdir()
                        removed_count += 1
                        logger.info(
                            f"Removed empty directory: {dir_path.relative_to(self.media_root)}"
                        )
                except OSError as e:
                    logger.debug(f"Could not remove directory {dir_path}: {e}")
                except Exception as e:
                    logger.warning(f"Error checking directory {dir_path}: {e}")

        return removed_count

    def _count_empty_directories(self) -> int:
        """
        Count empty directories in the uploads folder (for dry run).

        Returns:
            int: Number of empty directories that would be removed
        """
        empty_count = 0

        if not self.uploads_dir.exists():
            return empty_count

        for root, dirs, files in os.walk(self.uploads_dir, topdown=False):
            for dir_name in dirs:
                dir_path = Path(root) / dir_name
                try:
                    if dir_path.exists() and self._is_directory_empty(dir_path):
                        empty_count += 1
                except Exception as e:
                    logger.debug(f"Error checking directory {dir_path}: {e}")

        return empty_count

    def _is_directory_empty(self, dir_path: Path) -> bool:
        """
        Check if a directory is empty (no files or subdirectories).

        Args:
            dir_path: Path to directory to check

        Returns:
            bool: True if directory is empty
        """
        try:
            return not any(dir_path.iterdir())
        except OSError:
            return False

    def cleanup_empty_directories_only(self, dry_run: bool = False) -> Dict[str, int]:
        """
        Clean up only empty directories without touching files.

        Args:
            dry_run: If True, only report what would be deleted

        Returns:
            Dict with cleanup statistics
        """
        stats = {"directories_found": 0, "directories_removed": 0, "errors": 0}

        if not dry_run:
            stats["directories_removed"] = self._cleanup_empty_directories()
        else:
            stats["directories_found"] = self._count_empty_directories()
            stats["directories_removed"] = stats[
                "directories_found"
            ]  # Would be removed

        logger.info(f"Directory cleanup completed: {stats}")
        return stats

    def get_storage_statistics(self) -> Dict[str, any]:
        """
        Get comprehensive storage statistics.

        Returns:
            Dict with storage statistics
        """
        stats = {
            "total_images": MediaImage.objects.count(),
            "total_files": MediaFile.objects.count(),
            "total_variants": ImageVariant.objects.count(),
            "images_with_variants": MediaImage.objects.filter(
                has_variants=True
            ).count(),
            "orphaned_files": len(self.get_orphaned_files()),
            "storage_usage": self._calculate_storage_usage(),
        }

        return stats

    def _calculate_storage_usage(self) -> Dict[str, int]:
        """Calculate storage usage by type."""
        usage = {
            "total_bytes": 0,
            "images_bytes": 0,
            "variants_bytes": 0,
            "files_bytes": 0,
        }

        # Calculate MediaImage usage
        for media_image in MediaImage.objects.all():
            if media_image.image and default_storage.exists(media_image.image.name):
                try:
                    size = default_storage.size(media_image.image.name)
                    usage["images_bytes"] += size
                    usage["total_bytes"] += size
                except:
                    pass

        # Calculate ImageVariant usage
        for variant in ImageVariant.objects.all():
            if variant.image_file and default_storage.exists(variant.image_file.name):
                try:
                    size = default_storage.size(variant.image_file.name)
                    usage["variants_bytes"] += size
                    usage["total_bytes"] += size
                except:
                    pass

        # Calculate MediaFile usage
        for media_file in MediaFile.objects.all():
            if media_file.file and default_storage.exists(media_file.file.name):
                try:
                    size = default_storage.size(media_file.file.name)
                    usage["files_bytes"] += size
                    usage["total_bytes"] += size
                except:
                    pass

        return usage

    def validate_file_integrity(self) -> Dict[str, List[str]]:
        """
        Validate that all database-referenced files exist in storage.

        Returns:
            Dict with lists of missing files by type
        """
        missing_files = {"images": [], "variants": [], "files": []}

        # Check MediaImage files
        for media_image in MediaImage.objects.all():
            if media_image.image and not default_storage.exists(media_image.image.name):
                missing_files["images"].append(
                    f"{media_image.id}: {media_image.image.name}"
                )

        # Check ImageVariant files
        for variant in ImageVariant.objects.all():
            if variant.image_file and not default_storage.exists(
                variant.image_file.name
            ):
                missing_files["variants"].append(
                    f"{variant.id}: {variant.image_file.name}"
                )

        # Check MediaFile files
        for media_file in MediaFile.objects.all():
            if media_file.file and not default_storage.exists(media_file.file.name):
                missing_files["files"].append(
                    f"{media_file.id}: {media_file.file.name}"
                )

        return missing_files

    def organize_files_by_date(self) -> Dict[str, int]:
        """
        Organize existing files into date-based directory structure.
        This is useful for migrating existing installations.

        Returns:
            Dict with organization statistics
        """
        # This would be implemented for migration purposes
        # For now, return empty stats as new files are automatically organized
        return {"files_moved": 0, "directories_created": 0, "errors": 0}


def get_file_path_info(file_path: str) -> Dict[str, str]:
    """
    Extract information from a file path.

    Args:
        file_path: File path relative to MEDIA_ROOT

    Returns:
        Dict with path components
    """
    path_parts = Path(file_path).parts

    info = {
        "full_path": file_path,
        "filename": Path(file_path).name,
        "extension": Path(file_path).suffix.lower(),
        "directory": str(Path(file_path).parent),
    }

    # Extract date information if path follows our convention
    if len(path_parts) >= 6 and path_parts[0] == "uploads":
        try:
            # uploads/app/model/YYYY/MM/DD/filename
            info.update(
                {
                    "app_label": path_parts[1],
                    "model_name": path_parts[2],
                    "year": path_parts[3],
                    "month": path_parts[4],
                    "day": path_parts[5],
                }
            )
        except (IndexError, ValueError):
            pass

    return info


def is_image_file(filename: str) -> bool:
    """
    Check if a filename represents an image file.

    Args:
        filename: File name to check

    Returns:
        bool: True if filename has image extension
    """
    image_extensions = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".bmp", ".tiff"}
    return Path(filename).suffix.lower() in image_extensions


def format_file_size(size_bytes: int) -> str:
    """
    Format file size in human-readable format.

    Args:
        size_bytes: Size in bytes

    Returns:
        str: Formatted size string
    """
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB", "TB"]
    i = 0
    while size_bytes >= 1024 and i < len(size_names) - 1:
        size_bytes /= 1024.0
        i += 1

    return f"{size_bytes:.1f} {size_names[i]}"
