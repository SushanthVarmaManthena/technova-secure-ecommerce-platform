"""
Notification service for TechNova e-commerce platform.

This module provides functionality for creating, delivering, and managing
notifications across multiple channels (WebSocket, email, SMS) with support
for user preferences, batching, and templates.
"""

from typing import Dict, List, Optional, Any
from datetime import timedelta
from django.utils import timezone
from django.db.models import Q
from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer

from notifications.models import (
    Notification,
    NotificationPreference,
    NotificationTemplate,
)
from core.logging import log_service_call, AuditLogger, get_host_ip_address


class NotificationService:
    """
    Service for managing notifications across multiple delivery channels.

    Provides methods for creating notifications, managing user preferences,
    rendering templates, and delivering notifications via WebSocket, email, or SMS.
    """

    @staticmethod
    @log_service_call
    def create_notification(
        user,
        title: str,
        message: str,
        notification_type: str = "system",
        template_name: Optional[str] = None,
        template_vars: Optional[Dict[str, Any]] = None,
    ) -> Notification:
        """
        Create and deliver a notification to a user.

        Checks user preferences to determine delivery channels and whether
        to batch the notification or deliver immediately.

        Args:
            user: User to notify
            title: Notification title
            message: Notification message
            notification_type: Type of notification (order, product, system, etc.)
            template_name: Optional template name to use
            template_vars: Optional variables for template rendering

        Returns:
            Notification: Created notification instance

        Example:
            >>> NotificationService.create_notification(
            ...     user=user,
            ...     title="Order Shipped",
            ...     message="Your order has been shipped",
            ...     notification_type='order'
            ... )
        """
        # Render from template if provided
        if template_name and template_vars:
            title, message = NotificationService._render_template(
                template_name, template_vars
            )

        # Get user preferences
        preferences = NotificationService.get_user_preferences(user, notification_type)

        # Determine delivery channels
        channels = []
        if preferences.get("websocket_enabled", True):
            channels.append("websocket")
        if preferences.get("email_enabled", True):
            channels.append("email")
        if preferences.get("sms_enabled", False):
            channels.append("sms")

        # Create notification for each channel
        notifications = []
        for channel in channels:
            notification = Notification.objects.create(
                user=user,
                title=title,
                message=message,
                notification_type=notification_type,
                channel=channel,
            )
            notifications.append(notification)

        # Check if batching is enabled
        if preferences.get("batch_enabled", False):
            # Notification will be delivered by batch task
            pass
        else:
            # Deliver immediately
            for notification in notifications:
                NotificationService._deliver_notification(notification)

        # Log notification creation
        AuditLogger.log_data_access(
            user=user,
            resource_type="notification",
            resource_id=str(notifications[0].id) if notifications else "none",
            action="create",
            ip_address=get_host_ip_address(),
            user_agent="internal",
            details={
                "notification_type": notification_type,
                "channels": channels,
                "batched": preferences.get("batch_enabled", False),
            },
        )

        return notifications[0] if notifications else None

    @staticmethod
    @log_service_call
    def _deliver_notification(notification: Notification) -> None:
        """
        Deliver a notification via its specified channel.

        Args:
            notification: Notification to deliver
        """
        if notification.channel == "websocket":
            NotificationService._deliver_websocket(notification)
        elif notification.channel == "email":
            NotificationService._deliver_email(notification)
        elif notification.channel == "sms":
            NotificationService._deliver_sms(notification)

    @staticmethod
    def _deliver_websocket(notification: Notification) -> None:
        """Deliver notification via WebSocket."""
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{notification.user.id}",
            {
                "type": "send_notification",
                "message": {
                    "id": str(notification.id),
                    "title": notification.title,
                    "message": notification.message,
                    "notification_type": notification.notification_type,
                    "created_at": notification.created_at.isoformat(),
                },
            },
        )

    @staticmethod
    def _deliver_email(notification: Notification) -> None:
        """Deliver notification via email."""
        from mailing.services import EmailService

        # Use the email service to create log and send email
        EmailService.send_transactional_email(
            recipient=notification.user.email,
            subject=notification.title,
            body=notification.message,
        )

    @staticmethod
    def _deliver_sms(notification: Notification) -> None:
        """Deliver notification via SMS (placeholder)."""
        # TODO: Implement SMS delivery using Twilio or similar service
        pass

    @staticmethod
    @log_service_call
    def batch_deliver_notifications(user) -> int:
        """
        Deliver all pending batched notifications for a user.

        Args:
            user: User to deliver notifications for

        Returns:
            int: Number of notifications delivered

        Example:
            >>> NotificationService.batch_deliver_notifications(user)
            5
        """
        # Get undelivered notifications
        pending = Notification.objects.filter(user=user, is_read=False)

        count = 0
        for notification in pending:
            NotificationService._deliver_notification(notification)
            count += 1

        return count

    @staticmethod
    @log_service_call
    def get_user_preferences(user, notification_type: str) -> Dict[str, Any]:
        """
        Get user notification preferences for a specific type.

        Args:
            user: User to get preferences for
            notification_type: Type of notification

        Returns:
            Dictionary of preference settings

        Example:
            >>> prefs = NotificationService.get_user_preferences(user, 'order')
            >>> print(prefs['email_enabled'])
            True
        """
        try:
            pref = NotificationPreference.objects.get(
                user=user, notification_type=notification_type
            )
            return {
                "websocket_enabled": pref.websocket_enabled,
                "email_enabled": pref.email_enabled,
                "sms_enabled": pref.sms_enabled,
                "batch_enabled": pref.batch_enabled,
                "batch_frequency": pref.batch_frequency,
            }
        except NotificationPreference.DoesNotExist:
            # Return defaults
            return {
                "websocket_enabled": True,
                "email_enabled": True,
                "sms_enabled": False,
                "batch_enabled": False,
                "batch_frequency": 60,
            }

    @staticmethod
    @log_service_call
    def update_user_preferences(
        user, notification_type: str, **preferences
    ) -> NotificationPreference:
        """
        Update user notification preferences.

        Args:
            user: User to update preferences for
            notification_type: Type of notification
            **preferences: Preference settings to update

        Returns:
            NotificationPreference: Updated preference instance

        Example:
            >>> NotificationService.update_user_preferences(
            ...     user=user,
            ...     notification_type='order',
            ...     email_enabled=False,
            ...     batch_enabled=True
            ... )
        """
        pref, created = NotificationPreference.objects.get_or_create(
            user=user, notification_type=notification_type
        )

        for key, value in preferences.items():
            if hasattr(pref, key):
                setattr(pref, key, value)

        pref.save()
        return pref

    @staticmethod
    def _render_template(template_name: str, variables: Dict[str, Any]) -> tuple:
        """
        Render a notification template with variables.

        Args:
            template_name: Name of template to render
            variables: Dictionary of template variables

        Returns:
            Tuple of (title, message)
        """
        try:
            template = NotificationTemplate.objects.get(
                name=template_name, is_active=True
            )

            title = template.title_template
            message = template.message_template

            # Simple variable substitution
            for key, value in variables.items():
                title = title.replace(f"{{{key}}}", str(value))
                message = message.replace(f"{{{key}}}", str(value))

            return title, message

        except NotificationTemplate.DoesNotExist:
            raise ValueError(f"Template not found: {template_name}")

    @staticmethod
    @log_service_call
    def mark_as_read(notification_id) -> Notification:
        """
        Mark a notification as read.

        Args:
            notification_id: ID of notification to mark as read

        Returns:
            Notification: Updated notification instance
        """
        notification = Notification.objects.get(id=notification_id)
        notification.is_read = True
        notification.read_at = timezone.now()
        notification.save()
        return notification

    @staticmethod
    def get_unread_count(user) -> int:
        """
        Get count of unread notifications for a user.

        Args:
            user: User to count notifications for

        Returns:
            int: Number of unread notifications
        """
        # Only count in-app notifications for UI badges.
        return Notification.objects.filter(
            user=user,
            channel="websocket",
            is_read=False,
        ).count()

    @staticmethod
    def get_notifications(user, limit: int = 10) -> List[Notification]:
        """
        Get recent notifications for a user.

        Args:
            user: User to get notifications for
            limit: Maximum number of notifications to return

        Returns:
            List of Notification instances
        """
        return list(
            Notification.objects.filter(user=user, channel="websocket").order_by(
                "-created_at"
            )[:limit]
        )

    @staticmethod
    def delete_notification(notification_id) -> bool:
        """
        Delete a notification.

        Args:
            notification_id: ID of notification to delete

        Returns:
            bool: True if deleted successfully
        """
        notification = Notification.objects.get(id=notification_id)
        notification.delete()
        return True

    @staticmethod
    def clear_notifications(user) -> bool:
        """
        Clear all notifications for a user.

        Args:
            user: User to clear notifications for

        Returns:
            bool: True if cleared successfully
        """
        Notification.objects.filter(user=user).delete()
        return True

    @staticmethod
    def get_unread_notifications(user, limit: int = 10) -> List[Notification]:
        """
        Get unread notifications for a user.

        Args:
            user: User to get notifications for
            limit: Maximum number of notifications to return

        Returns:
            List of unread Notification instances
        """
        return list(
            Notification.objects.filter(
                user=user, channel="websocket", is_read=False
            ).order_by("-created_at")[:limit]
        )

    @staticmethod
    def mark_all_as_read(user) -> bool:
        """
        Mark all notifications as read for a user.

        Args:
            user: User to mark notifications for

        Returns:
            bool: True if updated successfully
        """
        Notification.objects.filter(
            user=user,
            channel="websocket",
            is_read=False,
        ).update(is_read=True, read_at=timezone.now())
        return True

    @staticmethod
    def send_to_user(user_id: int, message: str) -> None:
        """
        Send a real-time message to a user via WebSocket.

        Args:
            user_id: ID of user to send to
            message: Message to send
        """
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"user_{user_id}", {"type": "send_notification", "message": message}
        )
