"""
Management command to cleanup old audit logs.

This command deletes audit logs older than a specified retention period
to manage database size and comply with data retention policies.
"""

from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from core.models import AuditLog


class Command(BaseCommand):
    """
    Cleanup old audit logs based on retention period.

    Usage:
        python manage.py cleanup_audit_logs --days=90
        python manage.py cleanup_audit_logs --days=180 --dry-run
    """

    help = "Delete audit logs older than specified retention period"

    def add_arguments(self, parser):
        """Add command arguments."""
        parser.add_argument(
            "--days",
            type=int,
            default=90,
            help="Retention period in days (default: 90)",
        )
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="Show what would be deleted without actually deleting",
        )

    def handle(self, *args, **options):
        """Execute the command."""
        retention_days = options["days"]
        dry_run = options["dry_run"]

        # Calculate cutoff date
        cutoff_date = timezone.now() - timedelta(days=retention_days)

        # Find old audit logs
        old_logs = AuditLog.objects.filter(timestamp__lt=cutoff_date)
        count = old_logs.count()

        if count == 0:
            self.stdout.write(
                self.style.SUCCESS(
                    f"No audit logs older than {retention_days} days found."
                )
            )
            return

        if dry_run:
            self.stdout.write(
                self.style.WARNING(
                    f"DRY RUN: Would delete {count} audit logs older than {retention_days} days "
                    f'(before {cutoff_date.strftime("%Y-%m-%d %H:%M:%S")})'
                )
            )

            # Show breakdown by event type
            self.stdout.write("\nBreakdown by event type:")
            for event_type, _ in AuditLog.EVENT_TYPES:
                type_count = old_logs.filter(event_type=event_type).count()
                if type_count > 0:
                    self.stdout.write(f"  {event_type}: {type_count}")
        else:
            # Delete old logs
            deleted_count, _ = old_logs.delete()

            self.stdout.write(
                self.style.SUCCESS(
                    f"Successfully deleted {deleted_count} audit logs older than {retention_days} days "
                    f'(before {cutoff_date.strftime("%Y-%m-%d %H:%M:%S")})'
                )
            )
