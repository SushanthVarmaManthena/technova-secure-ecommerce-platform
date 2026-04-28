"""
Media cleanup command for TechNova e-commerce platform.

This command identifies and removes orphaned media files that exist in
storage but have no corresponding database records.
"""

import logging
from django.core.management.base import BaseCommand
from media_library.storage import MediaStorageManager, format_file_size

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Clean up orphaned media files and validate file integrity"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be cleaned up without actually deleting files",
        )
        parser.add_argument(
            "--validate-only",
            action="store_true",
            help="Only validate file integrity without cleaning up",
        )
        parser.add_argument(
            "--verbose",
            action="store_true",
            help="Show detailed information about each file processed",
        )

    def handle(self, *args, **options):
        """Execute the cleanup command."""
        dry_run = options["dry_run"]
        validate_only = options["validate_only"]
        verbose = options["verbose"]

        if dry_run:
            self.stdout.write(
                self.style.WARNING("DRY RUN MODE - No files will be deleted")
            )

        storage_manager = MediaStorageManager()

        # Show current media statistics
        self._show_media_statistics(storage_manager)

        if validate_only:
            # Only perform validation
            self._validate_file_integrity(storage_manager, verbose)
        else:
            # Perform cleanup
            self._cleanup_orphaned_files(storage_manager, dry_run, verbose)

        # Show final statistics
        self.stdout.write("\n" + "=" * 50)
        self._show_media_statistics(storage_manager)

    def _show_media_statistics(self, storage_manager):
        """Display current media library statistics."""
        stats = storage_manager.get_storage_statistics()

        self.stdout.write(self.style.SUCCESS("\n=== MEDIA LIBRARY STATISTICS ==="))
        self.stdout.write(f"Total Images: {stats['total_images']}")
        self.stdout.write(f"Total Files: {stats['total_files']}")
        self.stdout.write(f"Total Variants: {stats['total_variants']}")
        self.stdout.write(f"Images with Variants: {stats['images_with_variants']}")
        self.stdout.write(f"Orphaned Files: {stats['orphaned_files']}")

        storage_usage = stats["storage_usage"]
        self.stdout.write(f"\nStorage Usage:")
        self.stdout.write(
            f"  Images: {format_file_size(storage_usage['images_bytes'])}"
        )
        self.stdout.write(
            f"  Variants: {format_file_size(storage_usage['variants_bytes'])}"
        )
        self.stdout.write(f"  Files: {format_file_size(storage_usage['files_bytes'])}")
        self.stdout.write(f"  Total: {format_file_size(storage_usage['total_bytes'])}")
        self.stdout.write("=" * 35)

    def _validate_file_integrity(self, storage_manager, verbose):
        """Validate that all database-referenced files exist in storage."""
        self.stdout.write(self.style.WARNING("\n=== VALIDATING FILE INTEGRITY ==="))

        missing_files = storage_manager.validate_file_integrity()

        total_missing = sum(len(files) for files in missing_files.values())

        if total_missing == 0:
            self.stdout.write(
                self.style.SUCCESS("✓ All database-referenced files exist in storage")
            )
        else:
            self.stdout.write(
                self.style.ERROR(f"✗ Found {total_missing} missing files:")
            )

            for file_type, files in missing_files.items():
                if files:
                    self.stdout.write(f"\nMissing {file_type}:")
                    for file_info in files:
                        if verbose:
                            self.stdout.write(f"  - {file_info}")
                        else:
                            # Show just the count for non-verbose mode
                            pass

                    if not verbose and files:
                        self.stdout.write(
                            f"  {len(files)} missing files (use --verbose for details)"
                        )

    def _cleanup_orphaned_files(self, storage_manager, dry_run, verbose):
        """Clean up orphaned files and empty directories."""
        self.stdout.write(self.style.WARNING("\n=== CLEANING UP ORPHANED FILES ==="))

        # Get list of orphaned files first
        orphaned_files = storage_manager.get_orphaned_files()

        if not orphaned_files:
            self.stdout.write(self.style.SUCCESS("✓ No orphaned files found"))
        else:
            self.stdout.write(f"Found {len(orphaned_files)} orphaned files")

            if verbose:
                self.stdout.write("\nOrphaned files:")
                for file_path in orphaned_files[:10]:  # Show first 10
                    self.stdout.write(f"  - {file_path}")

                if len(orphaned_files) > 10:
                    self.stdout.write(f"  ... and {len(orphaned_files) - 10} more")

        if dry_run:
            # Calculate what would be freed
            total_size = 0
            for file_path in orphaned_files:
                try:
                    full_path = storage_manager.media_root / file_path
                    if full_path.exists():
                        total_size += full_path.stat().st_size
                except:
                    pass

            # Count empty directories
            empty_dirs = storage_manager._count_empty_directories()

            self.stdout.write(f"\nWould delete {len(orphaned_files)} files")
            self.stdout.write(f"Would free {format_file_size(total_size)} of storage")
            self.stdout.write(f"Would remove {empty_dirs} empty directories")
        else:
            # Perform actual cleanup
            self.stdout.write("\nCleaning up orphaned files and empty directories...")

            stats = storage_manager.cleanup_orphaned_files(dry_run=False)

            self.stdout.write(self.style.SUCCESS(f"\n✓ Cleanup completed:"))
            self.stdout.write(f"  Files found: {stats['files_found']}")
            self.stdout.write(f"  Files deleted: {stats['files_deleted']}")
            self.stdout.write(
                f"  Storage freed: {format_file_size(stats['bytes_freed'])}"
            )
            self.stdout.write(f"  Directories removed: {stats['directories_removed']}")

            if stats["errors"] > 0:
                self.stdout.write(
                    self.style.WARNING(f"  Errors encountered: {stats['errors']}")
                )

    def _show_cleanup_recommendations(self, storage_manager):
        """Show recommendations for media library maintenance."""
        self.stdout.write(self.style.WARNING("\n=== MAINTENANCE RECOMMENDATIONS ==="))

        stats = storage_manager.get_storage_statistics()

        recommendations = []

        # Check for images without variants
        images_without_variants = stats["total_images"] - stats["images_with_variants"]
        if images_without_variants > 0:
            recommendations.append(
                f"Consider generating variants for {images_without_variants} images "
                "using: python manage.py regenerate_variants"
            )

        # Check for orphaned files
        if stats["orphaned_files"] > 0:
            recommendations.append(
                f"Clean up {stats['orphaned_files']} orphaned files "
                "using: python manage.py cleanup_media"
            )

        # Check storage usage
        total_mb = stats["storage_usage"]["total_bytes"] / (1024 * 1024)
        if total_mb > 1000:  # > 1GB
            recommendations.append(
                f"Large storage usage ({total_mb:.1f} MB). "
                "Consider implementing storage optimization strategies."
            )

        if recommendations:
            for i, rec in enumerate(recommendations, 1):
                self.stdout.write(f"{i}. {rec}")
        else:
            self.stdout.write(self.style.SUCCESS("✓ No maintenance issues detected"))

        self.stdout.write("=" * 40)
