"""
Email service for TechNova e-commerce platform.

This module provides the EmailService class for creating email log entries
and dispatching transactional emails asynchronously via Celery tasks.
Supports plain text, HTML, and Django template-based emails.
"""

from urllib.parse import urljoin, urlparse

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.html import strip_tags

from ..models import EmailLog
from ..tasks import send_async_email, send_html_email


class EmailService:
    """
    Service for sending transactional emails.

    Provides methods for creating EmailLog records and dispatching
    email delivery via Celery background tasks. Supports rendering
    Django templates as email body content.
    """

    @staticmethod
    def _get_protocol():
        """
        Get the default URL protocol from settings.

        Returns:
            str: 'https' or 'http' (defaults to 'https')
        """
        return getattr(settings, "DEFAULT_PROTOCOL", "https") or "https"

    @staticmethod
    def _get_domain():
        """
        Get the site domain from settings or derive it from FRONTEND_URL.

        Returns:
            str: Domain name (defaults to 'localhost')
        """
        domain = getattr(settings, "DOMAIN", "") or ""
        if domain:
            return domain
        frontend_url = getattr(settings, "FRONTEND_URL", "") or ""
        if frontend_url:
            parsed = urlparse(frontend_url)
            if parsed.netloc:
                return parsed.netloc
        return "localhost"

    @staticmethod
    def _get_frontend_url():
        """
        Get the frontend URL from FRONTEND_URL setting.

        Returns:
            str: Frontend URL with protocol (e.g. 'https://example.com')
        """
        frontend_url = getattr(settings, "FRONTEND_URL", "") or ""
        if frontend_url:
            return frontend_url.rstrip("/")
        protocol = EmailService._get_protocol()
        domain = EmailService._get_domain()
        return f"{protocol}://{domain}"

    @staticmethod
    def _build_static_url():
        """
        Build the absolute static files URL for use in email templates.
        Uses FRONTEND_URL for static assets (served by Next.js public folder).

        Next.js serves public/ files from root, not /static/
        e.g., /images/logo/brand-mark.svg (not /static/images/...)

        Returns:
            str: Absolute URL for static files
        """
        return EmailService._get_frontend_url()

    @staticmethod
    def _render_template(template_name, context, subject):
        """
        Render a Django email template to HTML string.

        Injects default context variables (subject, year, static_url, logo_url)
        before rendering the template.

        Args:
            template_name (str): Django template path
            context (dict): Template context variables (optional)
            subject (str): Email subject for template context

        Returns:
            str: Rendered HTML string
        """
        ctx = dict(context or {})
        ctx.setdefault("subject", subject)
        ctx.setdefault("year", timezone.now().year)
        ctx.setdefault("static_url", EmailService._build_static_url())
        ctx.setdefault("logo_url", getattr(settings, "EMAIL_LOGO_URL", ""))
        return render_to_string(template_name, ctx)

    @staticmethod
    def create_email_log(data):
        """
        Create an EmailLog record from provided data.

        If a template_name is provided but no html_body, renders the template.
        If no body is provided, strips tags from html_body to create plain text.

        Args:
            data (dict): Email data containing:
                - recipient (str): Recipient email address
                - subject (str): Email subject
                - body (str): Plain text body (optional)
                - html_body (str): HTML body (optional)
                - template_name (str): Template to render (optional)
                - context (dict): Template context (optional)
                - status (str): Initial status (default: 'pending')
                - error_message (str): Error details (optional)

        Returns:
            EmailLog: Created email log entry
        """
        html_body = data.get("html_body")
        if not html_body and data.get("template_name"):
            html_body = EmailService._render_template(
                data["template_name"],
                data.get("context"),
                data["subject"],
            )
        body = data.get("body") or strip_tags(html_body or "")
        return EmailLog.objects.create(
            recipient=data["recipient"],
            subject=data["subject"],
            body=body,
            html_body=html_body,
            status=data.get("status", "pending"),
            error_message=data.get("error_message"),
        )

    @staticmethod
    def send_transactional_email(
        recipient,
        subject,
        body=None,
        html_body=None,
        template_name=None,
        context=None,
    ):
        """
        Create an EmailLog entry and dispatch async email delivery.

        Renders the template if template_name is provided. Creates an
        EmailLog record and dispatches a Celery task for async delivery.

        Args:
            recipient (str): Recipient email address
            subject (str): Email subject line
            body (str): Plain text email body (optional, auto-generated if not provided)
            html_body (str): HTML email body (optional)
            template_name (str): Django template path to render (optional)
            context (dict): Template context variables (optional)

        Returns:
            EmailLog: Created email log entry with status 'pending'
        """
        if not html_body and template_name:
            html_body = EmailService._render_template(template_name, context, subject)
        if body is None:
            body = strip_tags(html_body or "")
        log = EmailLog.objects.create(
            recipient=recipient,
            subject=subject,
            body=body,
            html_body=html_body,
        )
        if template_name:
            ctx = dict(context or {})
            ctx["email_log_id"] = str(log.id)
            ctx["html_body"] = html_body
            send_html_email.delay(
                subject=subject,
                to_email=recipient,
                template_name=template_name,
                context=ctx,
            )
        else:
            send_async_email.delay(str(log.id))
        return log
