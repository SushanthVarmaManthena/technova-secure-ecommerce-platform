"""
Celery tasks for notification management.

This module provides background tasks for notification cleanup,
batch delivery, and scheduled notification processing.
"""

import logging
import time
from datetime import timedelta
from celery import shared_task
from django.utils import timezone

logger = logging.getLogger(__name__)


@shared_task
def cleanup_old_notifications(days: int = 30):
    """
    Clean up old read notifications.

    Removes notifications that have been read and are older than
    the specified number of days.

    Args:
        days: Number of days to retain read notifications (default: 30)

    Example:
        >>> cleanup_old_notifications.delay(30)
    """
    start_time = time.time()
    logger.info(f"Starting notification cleanup: days={days}")

    try:
        from notifications.models import Notification

        cutoff_date = timezone.now() - timedelta(days=days)

        # Delete old read notifications
        deleted_count, _ = Notification.objects.filter(
            is_read=True, read_at__lt=cutoff_date
        ).delete()

        duration = time.time() - start_time
        logger.info(
            f"Notification cleanup completed: deleted={deleted_count}, duration={duration:.2f}s",
            extra={
                "task": "cleanup_old_notifications",
                "deleted_count": deleted_count,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {"deleted_count": deleted_count, "cutoff_date": cutoff_date.isoformat()}

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Notification cleanup failed: error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "cleanup_old_notifications",
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def batch_deliver_user_notifications(user_id: int):
    """
    Deliver batched notifications for a specific user.

    Args:
        user_id: ID of user to deliver notifications for

    Example:
        >>> batch_deliver_user_notifications.delay(123)
    """
    start_time = time.time()
    logger.info(f"Starting batch notification delivery: user_id={user_id}")

    try:
        from accounts.models import User
        from notifications.services.notification_service import NotificationService

        user = User.objects.get(id=user_id)
        count = NotificationService.batch_deliver_notifications(user)

        duration = time.time() - start_time
        logger.info(
            f"Batch delivery completed: user_id={user_id}, count={count}, duration={duration:.2f}s",
            extra={
                "task": "batch_deliver_user_notifications",
                "user_id": user_id,
                "notification_count": count,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {"user_id": user_id, "notifications_delivered": count}

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Batch delivery failed: user_id={user_id}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "batch_deliver_user_notifications",
                "user_id": user_id,
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def process_batched_notifications():
    """
    Process all batched notifications for users with batch preferences.

    This task should be run periodically (e.g., every 15 minutes) to
    deliver batched notifications based on user preferences.

    Example:
        >>> process_batched_notifications.delay()
    """
    start_time = time.time()
    logger.info("Starting batched notification processing")

    try:
        from notifications.models import NotificationPreference
        from accounts.models import User

        # Get users with batch preferences enabled
        batch_prefs = NotificationPreference.objects.filter(
            batch_enabled=True
        ).select_related("user")

        users_processed = 0
        total_notifications = 0

        for pref in batch_prefs:
            # Check if it's time to deliver based on batch_frequency
            # For simplicity, deliver for all users in this run
            count = batch_deliver_user_notifications.delay(pref.user.id)
            users_processed += 1

        duration = time.time() - start_time
        logger.info(
            f"Batched notification processing completed: users={users_processed}, duration={duration:.2f}s",
            extra={
                "task": "process_batched_notifications",
                "users_processed": users_processed,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {"users_processed": users_processed}

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Batched notification processing failed: error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "process_batched_notifications",
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise
