"""
Core serializers for TechNova e-commerce platform.

This module provides serializers for core models including AuditLog.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import AuditLog

User = get_user_model()


class UserMinimalSerializer(serializers.ModelSerializer):
    """Minimal user serializer for audit log user representation."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")


class AuditLogSerializer(serializers.ModelSerializer):
    """
    Serializer for AuditLog model with nested user data.
    """

    user = UserMinimalSerializer(read_only=True)

    class Meta:
        model = AuditLog
        fields = (
            "id",
            "event_type",
            "user",
            "action",
            "resource",
            "success",
            "ip_address",
            "user_agent",
            "details",
            "timestamp",
        )
