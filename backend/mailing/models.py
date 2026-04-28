"""
Mailing models for TechNova e-commerce platform.

This module defines the EmailLog model for tracking all email
communications sent by the platform.
"""

import uuid
from django.db import models
from django.conf import settings


class EmailLog(models.Model):
    """
    Log entry for a sent or pending email.

    Tracks email communications including recipient, subject, content,
    delivery status, and any error messages from failed sends.

    Attributes:
        id (UUID): Unique log entry identifier
        recipient (str): Recipient email address
        subject (str): Email subject line
        body (str): Plain text email body
        html_body (str): HTML email body (optional)
        status (str): Delivery status - 'pending', 'sent', or 'failed'
        error_message (str): Error details if delivery failed (optional)
        created_at (DateTime): When the log entry was created
    """

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("sent", "Sent"),
        ("failed", "Failed"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    recipient = models.EmailField()
    subject = models.CharField(max_length=255)
    body = models.TextField()
    html_body = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending")
    error_message = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        """Return a string describing this email log entry."""
        return f"{self.recipient} - {self.subject}"
