"""
Notification models for TechNova e-commerce platform.

This module defines the Notification model for storing user notifications
delivered via WebSocket or displayed in the notification center.
"""

import uuid
from django.db import models
from django.conf import settings


class Notification(models.Model):
    """
    System notification for a user.

    Stores notifications to be delivered to users in real-time via WebSocket
    or displayed in the notification center. Tracks read status.

    Attributes:
        id (UUID): Unique notification identifier
        user (ForeignKey): Recipient user
        title (str): Notification title/headline
        message (str): Notification body text
        notification_type (str): Type of notification (order, product, system, etc.)
        channel (str): Delivery channel (websocket, email, sms)
        is_read (bool): Whether the notification has been read
        created_at (DateTime): When the notification was created
        read_at (DateTime): When the notification was read
    """

    NOTIFICATION_TYPES = [
        ("order", "Order"),
        ("product", "Product"),
        ("system", "System"),
        ("promotion", "Promotion"),
        ("account", "Account"),
    ]

    CHANNELS = [
        ("websocket", "WebSocket"),
        ("email", "Email"),
        ("sms", "SMS"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications"
    )
    title = models.CharField(max_length=255)
    message = models.TextField()
    notification_type = models.CharField(
        max_length=50, choices=NOTIFICATION_TYPES, default="system"
    )
    channel = models.CharField(max_length=50, choices=CHANNELS, default="websocket")
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    read_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["user", "is_read"]),
            models.Index(fields=["user", "notification_type"]),
            models.Index(fields=["created_at"]),
        ]

    def __str__(self):
        """Return a string describing this notification."""
        return f"{self.user.email} - {self.title}"


class NotificationPreference(models.Model):
    """
    User preferences for notification delivery.

    Allows users to control which types of notifications they receive
    and through which channels.

    Attributes:
        id (UUID): Unique preference identifier
        user (ForeignKey): User who owns these preferences
        notification_type (str): Type of notification
        websocket_enabled (bool): Receive via WebSocket
        email_enabled (bool): Receive via email
        sms_enabled (bool): Receive via SMS
        batch_enabled (bool): Batch notifications instead of immediate delivery
        batch_frequency (int): Minutes between batched notifications
    """

    NOTIFICATION_TYPES = [
        ("order", "Order"),
        ("product", "Product"),
        ("system", "System"),
        ("promotion", "Promotion"),
        ("account", "Account"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notification_preferences",
    )
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    websocket_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    batch_enabled = models.BooleanField(default=False)
    batch_frequency = models.IntegerField(
        default=60, help_text="Minutes between batched notifications"
    )

    class Meta:
        unique_together = ["user", "notification_type"]
        indexes = [
            models.Index(fields=["user", "notification_type"]),
        ]

    def __str__(self):
        """Return a string describing this preference."""
        return f"{self.user.email} - {self.notification_type}"


class NotificationTemplate(models.Model):
    """
    Template for notification messages.

    Stores reusable templates for different notification types
    with variable substitution support.

    Attributes:
        id (UUID): Unique template identifier
        name (str): Template name/identifier
        notification_type (str): Type of notification
        title_template (str): Template for notification title
        message_template (str): Template for notification message
        variables (str): JSON list of available variables
        is_active (bool): Whether template is active
    """

    NOTIFICATION_TYPES = [
        ("order", "Order"),
        ("product", "Product"),
        ("system", "System"),
        ("promotion", "Promotion"),
        ("account", "Account"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    notification_type = models.CharField(max_length=50, choices=NOTIFICATION_TYPES)
    title_template = models.CharField(max_length=255)
    message_template = models.TextField()
    variables = models.JSONField(
        default=list, help_text="List of available template variables"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["notification_type", "is_active"]),
        ]

    def __str__(self):
        """Return a string describing this template."""
        return f"{self.name} ({self.notification_type})"
