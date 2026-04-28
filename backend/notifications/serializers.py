"""
Notification serializers for TechNova e-commerce platform.
"""

from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    """Serializer for Notification model."""

    class Meta:
        model = Notification
        fields = (
            "id",
            "user",
            "title",
            "message",
            "notification_type",
            "channel",
            "is_read",
            "created_at",
            "read_at",
        )
        read_only_fields = ("id", "is_read", "created_at", "read_at", "channel")
