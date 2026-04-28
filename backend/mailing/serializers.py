"""
Mailing serializers for TechNova e-commerce platform.

This module provides serializers for the EmailLog model, supporting
both plain text and template-based email creation.
"""

from rest_framework import serializers
from .models import EmailLog


class EmailLogSerializer(serializers.ModelSerializer):
    """
    Serializer for EmailLog model.

    Supports creating emails via plain text body, HTML body, or a
    template name with context. The template_name and context fields
    are write-only and used during email creation only.
    """

    body = serializers.CharField(required=False, allow_blank=True)
    html_body = serializers.CharField(required=False, allow_blank=True)
    template_name = serializers.CharField(
        write_only=True, required=False, allow_blank=True
    )
    context = serializers.JSONField(write_only=True, required=False)

    class Meta:
        model = EmailLog
        fields = (
            "id",
            "recipient",
            "subject",
            "body",
            "html_body",
            "template_name",
            "context",
            "status",
            "error_message",
            "created_at",
        )
        read_only_fields = ("id", "status", "error_message", "created_at")
