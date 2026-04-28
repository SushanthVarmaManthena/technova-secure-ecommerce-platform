"""
Celery tasks for asynchronous email delivery in TechNova.

This module provides Celery tasks for sending emails asynchronously,
supporting both plain text/HTML emails and template-based emails.
All tasks update the corresponding EmailLog entry with delivery status.
Includes retry logic with exponential backoff for failed deliveries.
"""

import logging
import time
from urllib.parse import urljoin, urlparse

from celery import shared_task
from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils import timezone
from django.utils.html import strip_tags

from .models import EmailLog

logger = logging.getLogger("mailing")


def _get_protocol():
    """
    Get the default URL protocol from settings.

    Returns:
        str: 'https' or 'http' (defaults to 'https')
    """
    return getattr(settings, "DEFAULT_PROTOCOL", "https") or "https"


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


def _get_frontend_url():
    """
    Get the frontend URL from FRONTEND_URL setting.

    Returns:
        str: Frontend URL with protocol (e.g. 'https://example.com')
    """
    frontend_url = getattr(settings, "FRONTEND_URL", "") or ""
    if frontend_url:
        return frontend_url.rstrip("/")
    protocol = _get_protocol()
    domain = _get_domain()
    return f"{protocol}://{domain}"


def _build_static_url():
    """
    Build the absolute static files URL for use in email templates.
    Uses FRONTEND_URL for static assets (served by Next.js public folder).

    Next.js serves public/ files from root, not /static/
    e.g., /images/logo/brand-mark.svg (not /static/images/...)

    Returns:
        str: Absolute URL for static files
    """
    return _get_frontend_url()


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_async_email(self, email_log_id):
    """
    Celery task to send an email from an existing EmailLog entry with retry logic.

    Reads the email content from the EmailLog record identified by
    email_log_id and sends it via Django's email backend. Updates the
    log status to 'sent' on success or 'failed' on error.

    Retries up to 3 times with exponential backoff (60s, 120s, 240s).

    Args:
        email_log_id (str): UUID of the EmailLog record to send

    Raises:
        Exception: Re-raises any exception after updating the log status
    """
    start_time = time.time()
    log = None

    try:
        logger.info(f"Starting email send task for log {email_log_id}")

        log = EmailLog.objects.get(id=email_log_id)
        text_content = log.body or ""
        html_content = log.html_body or ""

        if html_content:
            if not text_content:
                text_content = strip_tags(html_content)
            email = EmailMultiAlternatives(
                subject=log.subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[log.recipient],
            )
            email.attach_alternative(html_content, "text/html")
            email.send(fail_silently=False)
        else:
            email = EmailMultiAlternatives(
                subject=log.subject,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[log.recipient],
            )
            email.send(fail_silently=False)

        log.status = "sent"
        log.save(update_fields=["status"])

        duration = time.time() - start_time
        logger.info(
            f"Email sent successfully: log={email_log_id}, duration={duration:.2f}s",
            extra={
                "task": "send_async_email",
                "email_log_id": email_log_id,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

    except Exception as e:
        duration = time.time() - start_time

        if log is None:
            log = EmailLog.objects.filter(id=email_log_id).first()

        if log is not None:
            log.status = "failed"
            log.error_message = str(e)
            log.save(update_fields=["status", "error_message"])

        logger.error(
            f"Email send failed: log={email_log_id}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "send_async_email",
                "email_log_id": email_log_id,
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )

        # Retry with exponential backoff
        try:
            raise self.retry(exc=e, countdown=60 * (2**self.request.retries))
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for email log {email_log_id}")
            raise e


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def send_html_email(
    self, subject: str, to_email: str, template_name: str, context: dict
) -> None:
    """
    Celery task to render a template and send an HTML email with retry logic.

    Renders the specified Django template with the given context, then
    sends the resulting HTML email. If an email_log_id is present in the
    context, updates the corresponding EmailLog record with the delivery status.

    Retries up to 3 times with exponential backoff (60s, 120s, 240s).

    Args:
        subject (str): Email subject line
        to_email (str): Recipient email address
        template_name (str): Django template path to render (e.g., 'emails/welcome.html')
        context (dict): Template context variables. May include:
            - email_log_id (str): UUID of an existing EmailLog to update
            - html_body (str): Pre-rendered HTML to use instead of rendering template
            - Any template-specific variables

    Returns:
        None
    """
    start_time = time.time()

    if not to_email:
        logger.warning("send_html_email: missing to_email subject=%s", subject)
        return

    logger.info(f"Starting HTML email send: subject={subject}, to={to_email}")

    ctx = dict(context or {})
    ctx.setdefault("subject", subject)
    ctx.setdefault("year", timezone.now().year)
    ctx.setdefault("protocol", _get_protocol())
    ctx.setdefault("domain", _get_domain())
    ctx.setdefault("static_url", _build_static_url())
    ctx.setdefault("logo_url", getattr(settings, "EMAIL_LOGO_URL", ""))

    html_content = ctx.get("html_body")
    if not html_content:
        html_content = render_to_string(template_name, ctx)
    text_content = strip_tags(html_content)

    email_log_id = ctx.get("email_log_id")
    log = None
    if email_log_id:
        log = EmailLog.objects.filter(id=email_log_id).first()

    try:
        email = EmailMultiAlternatives(
            subject=subject,
            body=text_content,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[to_email],
        )
        email.attach_alternative(html_content, "text/html")
        email.send(fail_silently=False)

        if log is not None:
            log.status = "sent"
            log.save(update_fields=["status"])

        duration = time.time() - start_time
        logger.info(
            f"HTML email sent: subject={subject}, to={to_email}, duration={duration:.2f}s",
            extra={
                "task": "send_html_email",
                "subject": subject,
                "recipient": to_email,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

    except Exception as exc:
        duration = time.time() - start_time

        if log is not None:
            log.status = "failed"
            log.error_message = str(exc)
            log.save(update_fields=["status", "error_message"])

        logger.error(
            f"HTML email failed: subject={subject}, to={to_email}, error={str(exc)}, duration={duration:.2f}s",
            extra={
                "task": "send_html_email",
                "subject": subject,
                "recipient": to_email,
                "duration_ms": duration * 1000,
                "error": str(exc),
                "success": False,
            },
        )

        # Retry with exponential backoff
        try:
            raise self.retry(exc=exc, countdown=60 * (2**self.request.retries))
        except self.MaxRetriesExceededError:
            logger.error(
                f"Max retries exceeded for HTML email: {subject} to {to_email}"
            )
            raise exc


@shared_task
def send_verification_email(
    user_email: str, verification_token: str, first_name: str = ""
) -> None:
    """
    Send email verification link to user.

    Args:
        user_email (str): User's email address
        verification_token (str): Email verification token
        first_name (str): User's first name (optional)

    Example:
        >>> send_verification_email.delay('user@example.com', 'token123', 'John')
    """
    start_time = time.time()
    logger.info(f"Sending verification email to {user_email}")

    verification_url = (
        f"{_get_protocol()}://{_get_domain()}/verify-email?token={verification_token}"
    )

    context = {
        "verification_url": verification_url,
        "user_email": user_email,
        "first_name": first_name,
    }

    send_html_email.delay(
        subject="Verify Your Email - TechNova",
        to_email=user_email,
        template_name="emails/verify_email.html",
        context=context,
    )

    duration = time.time() - start_time
    logger.info(f"Verification email queued: {user_email}, duration={duration:.2f}s")


@shared_task
def send_welcome_email(
    user_email: str, user_name: str = "", first_name: str = ""
) -> None:
    """
    Send welcome email to newly registered user.

    Args:
        user_email (str): User's email address
        user_name (str): User's name (optional)
        first_name (str): User's first name (optional)

    Example:
        >>> send_welcome_email.delay('user@example.com', 'John Doe', 'John')
    """
    start_time = time.time()
    logger.info(f"Sending welcome email to {user_email}")

    dashboard_url = f"{_get_protocol()}://{_get_domain()}/dashboard"

    context = {
        "user_name": user_name or user_email,
        "user_email": user_email,
        "first_name": first_name,
        "dashboard_url": dashboard_url,
    }

    send_html_email.delay(
        subject="Welcome to TechNova!",
        to_email=user_email,
        template_name="emails/welcome_email.html",
        context=context,
    )

    duration = time.time() - start_time
    logger.info(f"Welcome email queued: {user_email}, duration={duration:.2f}s")


@shared_task
def send_password_reset_email(
    user_email: str, reset_token: str, first_name: str = ""
) -> None:
    """
    Send password reset link to user.

    Args:
        user_email (str): User's email address
        reset_token (str): Password reset token
        first_name (str): User's first name (optional)

    Example:
        >>> send_password_reset_email.delay('user@example.com', 'reset_token123', 'John')
    """
    start_time = time.time()
    logger.info(f"Sending password reset email to {user_email}")

    reset_url = (
        f"{_get_protocol()}://{_get_domain()}/reset-password?token={reset_token}"
    )

    context = {
        "reset_url": reset_url,
        "user_email": user_email,
        "first_name": first_name,
    }

    send_html_email.delay(
        subject="Reset Your Password - TechNova",
        to_email=user_email,
        template_name="emails/password_reset.html",
        context=context,
    )

    duration = time.time() - start_time
    logger.info(f"Password reset email queued: {user_email}, duration={duration:.2f}s")


@shared_task
def send_mfa_notification_email(
    user_email: str, action: str, user_name: str = "", first_name: str = ""
) -> None:
    """
    Send MFA status change notification to user.

    Args:
        user_email (str): User's email address
        action (str): MFA action ('enabled' or 'disabled')
        user_name (str): User's name (optional)
        first_name (str): User's first name (optional)

    Example:
        >>> send_mfa_notification_email.delay('user@example.com', 'enabled', 'John Doe', 'John')
    """
    start_time = time.time()
    logger.info(f"Sending MFA {action} notification to {user_email}")

    dashboard_url = f"{_get_protocol()}://{_get_domain()}/dashboard"

    template_name = f"emails/mfa_{action}.html"
    subject = f"MFA {action.capitalize()} - TechNova"

    context = {
        "user_name": user_name or user_email,
        "user_email": user_email,
        "first_name": first_name,
        "action": action,
        "dashboard_url": dashboard_url,
    }

    send_html_email.delay(
        subject=subject,
        to_email=user_email,
        template_name=template_name,
        context=context,
    )

    duration = time.time() - start_time
    logger.info(
        f"MFA notification email queued: {user_email}, action={action}, duration={duration:.2f}s"
    )


@shared_task
def send_order_confirmation_email(
    user_email: str, order_id: str, order_details: dict
) -> None:
    """
    Send order confirmation email to customer.

    Args:
        user_email (str): Customer's email address
        order_id (str): Order ID
        order_details (dict): Order details including items, total, shipping address

    Example:
        >>> order_details = {
        ...     'order_number': '12345',
        ...     'total': '99.99',
        ...     'items': [...],
        ...     'shipping_address': {...}
        ... }
        >>> send_order_confirmation_email.delay('user@example.com', 'uuid', order_details)
    """
    start_time = time.time()
    logger.info(
        f"Sending order confirmation email to {user_email} for order {order_id}"
    )

    context = {
        "user_email": user_email,
        "order_id": order_id,
        "order_details": order_details,
        "order_url": f"{_get_protocol()}://{_get_domain()}/orders/{order_id}",
    }

    send_html_email.delay(
        subject=f"Order Confirmation #{order_details.get('order_number', order_id)} - TechNova",
        to_email=user_email,
        template_name="emails/order_confirmation.html",
        context=context,
    )

    duration = time.time() - start_time
    logger.info(
        f"Order confirmation email queued: {user_email}, order={order_id}, duration={duration:.2f}s"
    )


@shared_task
def send_payment_failed_email(order_id: str, failure_message: str) -> None:
    """
    Notify the customer that their payment failed.

    Args:
        order_id (str): Order UUID string
        failure_message (str): Stripe failure message to display
    """
    logger.info(f"Sending payment-failed email for order {order_id}")

    try:
        from orders.models import Order

        order = Order.objects.select_related("user").get(id=order_id)
    except Exception as e:
        logger.error(f"send_payment_failed_email: could not load order {order_id}: {e}")
        return

    context = {
        "user_name": order.user.get_full_name() or order.user.email,
        "user_email": order.user.email,
        "order_id": order_id,
        "order_number": str(order.id)[:8].upper(),
        "failure_message": failure_message,
        "retry_url": f"{_get_protocol()}://{_get_domain()}/orders/{order_id}",
        "header_title": "Payment Failed",
    }

    send_html_email.delay(
        subject=f"Payment Failed for Order #{context['order_number']} - TechNova",
        to_email=order.user.email,
        template_name="emails/payment_failed.html",
        context=context,
    )

    logger.info(f"Payment-failed email queued for order {order_id}")
