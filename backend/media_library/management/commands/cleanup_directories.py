"""
Management command to clean up empty directories in media storage.

This command removes empty directories from the media uploads folder,
helping to keep the storage organized and clean.
"""

import logging
from django.core.management.base import BaseCommand, CommandError
from media_library.storage import MediaStorageManager

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    """
    Clean up empty directories in media storage.

    This command removes empty directories from the uploads folder,
    which can accumulate over time as files are deleted.
    """

    help = "Clean up empty directories in media storage"

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be deleted without actually deleting",
        )
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Skip confirmation prompt (use with caution)",
        )

    def handle(self, *args, **options):
        """Execute the command."""
        dry_run = options["dry_run"]
        confirm = options["confirm"]

        self.stdout.write(
            self.style.WARNING(
                "This command will remove empty directories from media storage."
            )
        )

        if dry_run:
            self.stdout.write(
                self.style.NOTICE(
                    "DRY RUN MODE: No directories will actually be deleted."
                )
            )

        # Confirmation prompt
        if not confirm and not dry_run:
            response = input("Are you sure you want to proceed? [y/N]: ")
            if response.lower() not in ["y", "yes"]:
                self.stdout.write(self.style.ERROR("Operation cancelled."))
                return

        try:
            storage_manager = MediaStorageManager()

            self.stdout.write("Starting directory cleanup...")

            # Perform cleanup
            result = storage_manager.cleanup_empty_directories_only(dry_run=dry_run)

            # Display results
            if dry_run:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Found {result["directories_found"]} empty directories that would be removed.'
                    )
                )
            else:
                self.stdout.write(
                    self.style.SUCCESS(
                        f'Successfully removed {result["directories_removed"]} empty directories.'
                    )
                )

            if result["errors"] > 0:
                self.stdout.write(
                    self.style.WARNING(
                        f'Encountered {result["errors"]} errors during cleanup.'
                    )
                )

            self.stdout.write(self.style.SUCCESS("Directory cleanup completed."))

        except Exception as e:
            logger.error(f"Directory cleanup command failed: {e}")
            raise CommandError(f"Directory cleanup failed: {str(e)}")
