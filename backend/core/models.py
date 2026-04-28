"""
Core models for TechNova backend.

This module contains shared models like AuditLog that are used
across multiple applications.
"""

import uuid
from django.db import models
from django.conf import settings


class AuditLog(models.Model):
    """
    Audit log for security-sensitive operations.

    Tracks authentication, authorization, data access, and administrative
    actions for security monitoring and compliance.

    Attributes:
        id (UUID): Unique audit log identifier
        event_type (str): Type of event (auth, permission, data_access, etc.)
        user (ForeignKey): User who performed the action (nullable)
        action (str): Action performed
        resource (str): Resource affected (optional)
        success (bool): Whether the action succeeded
        ip_address (GenericIPAddress): Client IP address
        user_agent (str): Client user agent string
        details (JSON): Additional event details
        timestamp (DateTime): Event timestamp
    """

    EVENT_TYPES = [
        ("auth", "Authentication"),
        ("permission", "Permission Check"),
        ("data_access", "Data Access"),
        ("data_modification", "Data Modification"),
        ("admin_action", "Admin Action"),
        ("payment", "Payment"),
        ("order", "Order"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    event_type = models.CharField(
        max_length=20, choices=EVENT_TYPES, help_text="Type of event being logged"
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        help_text="User who performed the action",
    )
    action = models.CharField(
        max_length=255, help_text="Action performed (e.g., 'login', 'create_order')"
    )
    resource = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Resource affected (e.g., 'Order:uuid')",
    )
    success = models.BooleanField(help_text="Whether the action succeeded")
    ip_address = models.GenericIPAddressField(help_text="Client IP address")
    user_agent = models.TextField(help_text="Client user agent string")
    details = models.JSONField(default=dict, help_text="Additional event details")
    timestamp = models.DateTimeField(auto_now_add=True, help_text="Event timestamp")

    class Meta:
        indexes = [
            models.Index(fields=["user", "timestamp"]),
            models.Index(fields=["event_type", "timestamp"]),
            models.Index(fields=["timestamp"]),
            models.Index(fields=["success", "timestamp"]),
        ]
        ordering = ["-timestamp"]
        verbose_name = "Audit Log"
        verbose_name_plural = "Audit Logs"

    def __str__(self):
        """String representation of the audit log."""
        user_str = self.user.email if self.user else "Anonymous"
        return f"{self.event_type} - {self.action} by {user_str} at {self.timestamp}"
