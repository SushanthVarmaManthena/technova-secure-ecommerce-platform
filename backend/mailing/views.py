"""
Mailing API views for TechNova e-commerce platform.

This module provides admin API endpoints for creating and sending
transactional emails via the EmailService.
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from .serializers import EmailLogSerializer
from .services import EmailService


class EmailLogCreateView(generics.CreateAPIView):
    """
    Admin endpoint to create and send a transactional email.

    Creates an EmailLog record and dispatches the email asynchronously
    via Celery. Supports plain text, HTML body, and template-based emails.

    POST /api/v1/mailing/send/
    Requires admin authentication.

    Request body example:
        {
            "recipient": "user@example.com",
            "subject": "Test Email",
            "template_name": "emails/welcome_email.html",
            "context": {"first_name": "John"}
        }
    """

    serializer_class = EmailLogSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Send a transactional email and return the log entry."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        log = EmailService.send_transactional_email(
            recipient=serializer.validated_data["recipient"],
            subject=serializer.validated_data["subject"],
            body=serializer.validated_data.get("body"),
            html_body=serializer.validated_data.get("html_body"),
            template_name=serializer.validated_data.get("template_name") or None,
            context=serializer.validated_data.get("context"),
        )
        output = self.get_serializer(log)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)
