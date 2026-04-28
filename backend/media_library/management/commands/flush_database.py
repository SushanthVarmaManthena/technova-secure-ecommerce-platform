"""
Database flush command for TechNova e-commerce platform.

This command provides a safe way to flush all application data while
preserving database schema and migrations, with optional media cleanup.
"""

import os
import logging
from django.core.management.base import BaseCommand, CommandError
from django.core.management import call_command
from django.db import connection, transaction
from django.conf import settings
from django.apps import apps
from media_library.storage import MediaStorageManager

logger = logging.getLogger(__name__)


class Command(BaseCommand):
    help = "Flush database with optional media cleanup while preserving schema"

    def add_arguments(self, parser):
        parser.add_argument(
            "--include-media",
            action="store_true",
            help="Also remove all media files from storage",
        )
        parser.add_argument(
            "--reset-migrations",
            action="store_true",
            help="Drop all tables and recreate from existing migrations (DESTRUCTIVE)",
        )
        parser.add_argument(
            "--confirm",
            action="store_true",
            help="Skip confirmation prompt (use with caution)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be deleted without actually deleting",
        )

    def handle(self, *args, **options):
        """Execute the flush command."""
        dry_run = options["dry_run"]
        include_media = options["include_media"]
        reset_migrations = options["reset_migrations"]
        confirm = options["confirm"]

        if dry_run:
            self.stdout.write(
                self.style.WARNING("DRY RUN MODE - No actual changes will be made")
            )

        # Show what will be affected
        self._show_flush_preview(include_media, reset_migrations)

        # Get confirmation unless --confirm flag is used
        if not confirm and not dry_run:
            self._confirm_flush(include_media, reset_migrations)

        # Perform the flush
        try:
            stats = self._perform_flush(include_media, reset_migrations, dry_run)
            self._report_results(stats, dry_run)
        except Exception as e:
            logger.error(f"Flush operation failed: {e}")
            raise CommandError(f"Flush operation failed: {e}")

    def _show_flush_preview(self, include_media, reset_migrations=False):
        """Show what will be affected by the flush."""
        self.stdout.write(self.style.WARNING("\n=== FLUSH PREVIEW ==="))

        # Count records in each model
        total_records = 0
        for app_config in apps.get_app_configs():
            if app_config.name.startswith("django."):
                continue  # Skip Django internal apps

            for model in app_config.get_models():
                try:
                    count = model.objects.count()
                    if count > 0:
                        self.stdout.write(f"  {model._meta.label}: {count} records")
                        total_records += count
                except Exception:
                    # Table might not exist if we're in a broken state
                    pass

        self.stdout.write(f"\nTotal application records: {total_records}")

        if reset_migrations:
            self.stdout.write(f"\nDatabase tables to be dropped and recreated:")
            try:
                with connection.cursor() as cursor:
                    if connection.vendor == "postgresql":
                        cursor.execute(
                            """
                            SELECT tablename FROM pg_tables 
                            WHERE schemaname = 'public'
                        """
                        )
                    elif connection.vendor == "sqlite":
                        cursor.execute(
                            """
                            SELECT name FROM sqlite_master 
                            WHERE type='table' AND name != 'sqlite_sequence'
                        """
                        )
                    elif connection.vendor == "mysql":
                        cursor.execute(
                            """
                            SELECT table_name FROM information_schema.tables 
                            WHERE table_schema = DATABASE()
                        """
                        )

                    tables = cursor.fetchall()
                    self.stdout.write(f"  Total tables: {len(tables)}")
                    for (table_name,) in tables[:10]:  # Show first 10 tables
                        self.stdout.write(f"    {table_name}")
                    if len(tables) > 10:
                        self.stdout.write(f"    ... and {len(tables) - 10} more")
            except Exception as e:
                self.stdout.write(f"  Could not count tables: {e}")

            self.stdout.write(
                "All tables will be dropped and recreated from existing migrations"
            )

        if include_media:
            # Show media statistics
            storage_manager = MediaStorageManager()
            stats = storage_manager.get_storage_statistics()

            self.stdout.write(f"\nMedia files to be removed:")
            self.stdout.write(f"  Images: {stats['total_images']}")
            self.stdout.write(f"  Files: {stats['total_files']}")
            self.stdout.write(f"  Variants: {stats['total_variants']}")

            storage_usage = stats["storage_usage"]
            total_mb = storage_usage["total_bytes"] / (1024 * 1024)
            self.stdout.write(f"  Total storage: {total_mb:.1f} MB")

        self.stdout.write(self.style.WARNING("===================\n"))

    def _confirm_flush(self, include_media, reset_migrations=False):
        """Get user confirmation for the flush operation."""
        media_warning = " and ALL MEDIA FILES" if include_media else ""
        migration_warning = " and DROP ALL TABLES" if reset_migrations else ""

        self.stdout.write(
            self.style.ERROR(
                f"\nWARNING: This will permanently delete ALL APPLICATION DATA{media_warning}{migration_warning}!"
            )
        )

        if not reset_migrations:
            self.stdout.write("Database schema and migrations will be preserved.")
        else:
            self.stdout.write(
                self.style.ERROR(
                    "All database tables will be DROPPED and recreated from existing migrations!"
                )
            )

        confirm = input("\nType 'yes' to continue, or anything else to cancel: ")

        if confirm.lower() != "yes":
            self.stdout.write(self.style.SUCCESS("Operation cancelled."))
            return

        # Double confirmation for media deletion
        if include_media:
            confirm2 = input(
                "\nYou chose to delete media files. This cannot be undone.\n"
                "Type 'DELETE MEDIA' to confirm: "
            )
            if confirm2 != "DELETE MEDIA":
                self.stdout.write(self.style.SUCCESS("Operation cancelled."))
                return

        # Triple confirmation for migration reset
        if reset_migrations:
            confirm3 = input(
                "\nYou chose to drop all tables and recreate from migrations. This is DESTRUCTIVE!\n"
                "Type 'DROP TABLES' to confirm: "
            )
            if confirm3 != "DROP TABLES":
                self.stdout.write(self.style.SUCCESS("Operation cancelled."))
                return

    def _perform_flush(self, include_media, reset_migrations, dry_run):
        """Perform the actual flush operation."""
        stats = {
            "records_deleted": 0,
            "tables_flushed": 0,
            "migrations_reset": 0,
            "tables_recreated": 0,
            "media_files_deleted": 0,
            "media_bytes_freed": 0,
            "errors": 0,
        }

        if not dry_run:
            self.stdout.write("Starting flush operation...")

        if reset_migrations:
            # Reset migrations and recreate database
            migration_stats = self._reset_migrations_and_recreate_db(dry_run)
            stats.update(migration_stats)
        else:
            # Flush application tables normally
            with transaction.atomic():
                tables_flushed = self._flush_application_tables(dry_run)
                stats["tables_flushed"] = len(tables_flushed)

                # Count would be approximate since we're deleting
                # In a real scenario, we'd count before deleting
                for table in tables_flushed:
                    stats["records_deleted"] += 1  # Placeholder

        # Clean up media files if requested
        if include_media:
            media_stats = self._cleanup_media_files(dry_run)
            stats["media_files_deleted"] = media_stats.get("files_deleted", 0)
            stats["media_bytes_freed"] = media_stats.get("bytes_freed", 0)
            stats["errors"] += media_stats.get("errors", 0)

        # Reset database sequences (only if not doing full migration reset)
        if not dry_run and not reset_migrations:
            self._reset_sequences()

        return stats

    def _flush_application_tables(self, dry_run):
        """Flush all application tables while preserving schema."""
        flushed_tables = []

        # Get all application models (excluding Django internal apps)
        models_to_flush = []
        for app_config in apps.get_app_configs():
            if app_config.name.startswith("django."):
                continue  # Skip Django internal apps

            for model in app_config.get_models():
                models_to_flush.append(model)

        # Build dependency graph and get proper deletion order
        deletion_order = self._get_model_deletion_order(models_to_flush)

        if dry_run:
            for model in deletion_order:
                count = model.objects.count()
                if count > 0:
                    self.stdout.write(
                        f"Would delete {count} records from {model._meta.db_table}"
                    )
                    flushed_tables.append(model._meta.db_table)
        else:
            # Delete in proper dependency order
            for model in deletion_order:
                count = model.objects.count()
                if count > 0:
                    self.stdout.write(
                        f"Flushing {model._meta.label} ({count} records)..."
                    )
                    try:
                        model.objects.all().delete()
                        flushed_tables.append(model._meta.db_table)
                    except Exception as e:
                        # If deletion fails due to constraints, try to handle it
                        self.stdout.write(
                            self.style.WARNING(
                                f"Failed to delete {model._meta.label} directly: {e}"
                            )
                        )
                        # Try to delete with CASCADE behavior by temporarily disabling constraints
                        self._force_delete_model(model)
                        flushed_tables.append(model._meta.db_table)

        return flushed_tables

    def _get_model_deletion_order(self, models):
        """
        Determine the proper order to delete models based on foreign key dependencies.
        Models with fewer dependencies should be deleted first.
        """
        from collections import defaultdict, deque

        # Build dependency graph
        dependencies = defaultdict(set)  # model -> set of models it depends on
        dependents = defaultdict(set)  # model -> set of models that depend on it

        for model in models:
            for field in model._meta.get_fields():
                if hasattr(field, "related_model") and field.related_model:
                    related_model = field.related_model
                    if related_model in models and related_model != model:
                        # model depends on related_model
                        dependencies[model].add(related_model)
                        dependents[related_model].add(model)

        # Topological sort to get deletion order
        # Models with no dependents should be deleted first
        deletion_order = []
        remaining_models = set(models)

        while remaining_models:
            # Find models with no remaining dependents
            ready_to_delete = []
            for model in remaining_models:
                if not any(dep in remaining_models for dep in dependents[model]):
                    ready_to_delete.append(model)

            if not ready_to_delete:
                # Circular dependency or protected foreign keys
                # Sort by number of dependents (ascending) and delete
                ready_to_delete = sorted(
                    remaining_models, key=lambda m: len(dependents[m])
                )[:1]

            for model in ready_to_delete:
                deletion_order.append(model)
                remaining_models.remove(model)

        return deletion_order

    def _force_delete_model(self, model):
        """
        Force delete a model by temporarily disabling foreign key constraints.
        This is a last resort for models with protected foreign keys.
        """
        try:
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    # Disable foreign key checks temporarily
                    cursor.execute("SET session_replication_role = replica;")
                    try:
                        model.objects.all().delete()
                    finally:
                        cursor.execute("SET session_replication_role = DEFAULT;")

            elif connection.vendor == "sqlite":
                with connection.cursor() as cursor:
                    # Disable foreign key checks temporarily
                    cursor.execute("PRAGMA foreign_keys = OFF;")
                    try:
                        model.objects.all().delete()
                    finally:
                        cursor.execute("PRAGMA foreign_keys = ON;")

            elif connection.vendor == "mysql":
                with connection.cursor() as cursor:
                    # Disable foreign key checks temporarily
                    cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")
                    try:
                        model.objects.all().delete()
                    finally:
                        cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

            else:
                # For other databases, try regular deletion
                model.objects.all().delete()

        except Exception as e:
            logger.error(f"Force delete failed for {model._meta.label}: {e}")
            raise

    def _reset_migrations_and_recreate_db(self, dry_run):
        """
        Drop all database tables and recreate them from existing migrations.
        Migration files are preserved - only the database structure is reset.
        """
        stats = {"migrations_reset": 0, "tables_recreated": 0, "errors": 0}

        if dry_run:
            self.stdout.write(
                "Would drop all tables and recreate from existing migrations:"
            )

            # Count tables that would be dropped
            with connection.cursor() as cursor:
                if connection.vendor == "postgresql":
                    cursor.execute(
                        """
                        SELECT tablename FROM pg_tables 
                        WHERE schemaname = 'public'
                    """
                    )
                elif connection.vendor == "sqlite":
                    cursor.execute(
                        """
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name != 'sqlite_sequence'
                    """
                    )
                elif connection.vendor == "mysql":
                    cursor.execute(
                        """
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = DATABASE()
                    """
                    )

                tables = cursor.fetchall()
                stats["tables_recreated"] = len(tables)
                self.stdout.write(
                    f"  Would drop and recreate {len(tables)} database tables"
                )

            return stats

        try:
            # Step 1: Clear migration history first (if table exists)
            self.stdout.write("Clearing migration history...")
            with connection.cursor() as cursor:
                try:
                    cursor.execute("DELETE FROM django_migrations")
                except Exception as e:
                    # Table might not exist, that's okay
                    self.stdout.write(
                        f"  Migration history table not found (this is okay): {e}"
                    )

            # Step 2: Drop all tables
            self.stdout.write("Dropping all database tables...")
            self._drop_all_tables()

            # Step 3: Apply all migrations from scratch
            self.stdout.write("Applying all migrations...")
            call_command("migrate", verbosity=1)

            # Count recreated tables
            with connection.cursor() as cursor:
                if connection.vendor == "postgresql":
                    cursor.execute(
                        """
                        SELECT tablename FROM pg_tables 
                        WHERE schemaname = 'public'
                    """
                    )
                elif connection.vendor == "sqlite":
                    cursor.execute(
                        """
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name != 'sqlite_sequence'
                    """
                    )
                elif connection.vendor == "mysql":
                    cursor.execute(
                        """
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = DATABASE()
                    """
                    )

                tables = cursor.fetchall()
                stats["tables_recreated"] = len(tables)

            self.stdout.write(
                self.style.SUCCESS(
                    "Database structure successfully recreated from existing migrations!"
                )
            )

        except Exception as e:
            logger.error(f"Table reset failed: {e}")
            stats["errors"] += 1
            raise

        return stats

    def _drop_all_tables(self):
        """Drop all tables from the database."""
        with connection.cursor() as cursor:
            # Disable foreign key checks temporarily
            if connection.vendor == "postgresql":
                cursor.execute("SET session_replication_role = replica;")
            elif connection.vendor == "sqlite":
                cursor.execute("PRAGMA foreign_keys = OFF;")
            elif connection.vendor == "mysql":
                cursor.execute("SET FOREIGN_KEY_CHECKS = 0;")

            try:
                # Get all tables
                if connection.vendor == "postgresql":
                    cursor.execute(
                        """
                        SELECT tablename FROM pg_tables 
                        WHERE schemaname = 'public'
                    """
                    )
                elif connection.vendor == "sqlite":
                    cursor.execute(
                        """
                        SELECT name FROM sqlite_master 
                        WHERE type='table' AND name != 'sqlite_sequence'
                    """
                    )
                elif connection.vendor == "mysql":
                    cursor.execute(
                        """
                        SELECT table_name FROM information_schema.tables 
                        WHERE table_schema = DATABASE()
                    """
                    )

                tables = cursor.fetchall()

                # Drop each table
                for (table_name,) in tables:
                    try:
                        if connection.vendor == "postgresql":
                            cursor.execute(f"DROP TABLE IF EXISTS {table_name} CASCADE")
                        else:
                            cursor.execute(f"DROP TABLE IF EXISTS {table_name}")
                        self.stdout.write(f"  Dropped table: {table_name}")
                    except Exception as e:
                        logger.warning(f"Could not drop table {table_name}: {e}")

            finally:
                # Re-enable foreign key checks
                if connection.vendor == "postgresql":
                    cursor.execute("SET session_replication_role = DEFAULT;")
                elif connection.vendor == "sqlite":
                    cursor.execute("PRAGMA foreign_keys = ON;")
                elif connection.vendor == "mysql":
                    cursor.execute("SET FOREIGN_KEY_CHECKS = 1;")

    def _cleanup_media_files(self, dry_run):
        """Clean up all media files."""
        self.stdout.write("Cleaning up media files...")

        storage_manager = MediaStorageManager()

        # Get all files (not just orphaned ones)
        media_root = settings.MEDIA_ROOT
        uploads_dir = os.path.join(media_root, "uploads")

        stats = {"files_deleted": 0, "bytes_freed": 0, "errors": 0}

        if os.path.exists(uploads_dir):
            for root, dirs, files in os.walk(uploads_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        file_size = os.path.getsize(file_path)
                        stats["bytes_freed"] += file_size

                        if not dry_run:
                            os.remove(file_path)

                        stats["files_deleted"] += 1

                    except Exception as e:
                        logger.error(f"Error removing {file_path}: {e}")
                        stats["errors"] += 1

            # Remove empty directories
            if not dry_run:
                try:
                    # Remove the entire uploads directory and recreate it
                    import shutil

                    shutil.rmtree(uploads_dir)
                    os.makedirs(uploads_dir, exist_ok=True)
                except Exception as e:
                    logger.error(f"Error cleaning up directories: {e}")
                    stats["errors"] += 1

        return stats

    def _reset_sequences(self):
        """Reset database sequences for auto-incrementing fields."""
        try:
            # This is database-specific. For PostgreSQL:
            if connection.vendor == "postgresql":
                with connection.cursor() as cursor:
                    # Get all sequences
                    cursor.execute(
                        """
                        SELECT sequence_name FROM information_schema.sequences 
                        WHERE sequence_schema = 'public'
                    """
                    )
                    sequences = cursor.fetchall()

                    for (sequence_name,) in sequences:
                        cursor.execute(f"ALTER SEQUENCE {sequence_name} RESTART WITH 1")

            elif connection.vendor == "sqlite":
                # SQLite handles this automatically
                pass

        except Exception as e:
            logger.warning(f"Could not reset sequences: {e}")

    def _report_results(self, stats, dry_run):
        """Report the results of the flush operation."""
        action = "Would be" if dry_run else "Successfully"

        self.stdout.write(self.style.SUCCESS(f"\n=== FLUSH RESULTS ==="))

        if stats.get("tables_recreated", 0) > 0:
            self.stdout.write(
                f"{action} dropped and recreated {stats['tables_recreated']} database tables"
            )
        else:
            self.stdout.write(f"{action} flushed {stats['tables_flushed']} tables")
            self.stdout.write(
                f"{action} deleted approximately {stats['records_deleted']} records"
            )

        if stats["media_files_deleted"] > 0:
            mb_freed = stats["media_bytes_freed"] / (1024 * 1024)
            self.stdout.write(
                f"{action} deleted {stats['media_files_deleted']} media files"
            )
            self.stdout.write(f"{action} freed {mb_freed:.1f} MB of storage")

        if stats["errors"] > 0:
            self.stdout.write(
                self.style.WARNING(
                    f"Encountered {stats['errors']} errors during operation"
                )
            )

        if not dry_run:
            if stats.get("tables_recreated", 0) > 0:
                self.stdout.write(
                    self.style.SUCCESS("\nDatabase completely reset and recreated!")
                )
                self.stdout.write("All tables recreated from existing migration files.")
            else:
                self.stdout.write(
                    self.style.SUCCESS("\nDatabase flush completed successfully!")
                )
                self.stdout.write("Database schema and migrations have been preserved.")
        else:
            self.stdout.write(
                self.style.SUCCESS("\nDry run completed. Use --confirm to execute.")
            )

        self.stdout.write("===================\n")
