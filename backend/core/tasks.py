"""
General Celery tasks for TechNova backend.

This module provides Celery tasks for background processing including
order processing, inventory synchronization, report generation, data exports,
notification delivery, and data retention cleanup.
"""

import logging
import time
import csv
import io
from datetime import timedelta
from celery import shared_task
from django.utils import timezone
from django.core.mail import EmailMessage
from django.conf import settings

logger = logging.getLogger(__name__)


@shared_task
def process_order(order_id):
    """
    Process an order after payment confirmation.

    Handles post-payment order processing including inventory updates,
    notification sending, and order status updates.

    Args:
        order_id (str): Order ID to process

    Example:
        >>> process_order.delay('order-uuid')
    """
    start_time = time.time()
    logger.info(f"Starting order processing for order {order_id}")

    try:
        from orders.models import Order
        from orders.services.order_service import OrderService
        from mailing.tasks import send_order_confirmation_email

        # Get order
        order = Order.objects.get(id=order_id)

        # Update order status to processing
        OrderService.update_order_status(order_id, "processing")

        # Prepare order details for email
        order_details = {
            "order_number": str(order.id)[:8],
            "total": str(order.total),
            "subtotal": str(order.subtotal),
            "tax": str(order.tax),
            "shipping": str(order.shipping),
            "items": [
                {
                    "title": item.product_snapshot.get("title", "Unknown"),
                    "quantity": item.quantity,
                    "price": str(item.price),
                }
                for item in order.items.all()
            ],
            "shipping_address": order.shipping_address,
        }

        # Send order confirmation email
        send_order_confirmation_email.delay(
            user_email=order.user.email,
            order_id=str(order.id),
            order_details=order_details,
        )

        duration = time.time() - start_time
        logger.info(
            f"Order processed successfully: {order_id}, duration={duration:.2f}s",
            extra={
                "task": "process_order",
                "order_id": str(order_id),
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Order processing failed: {order_id}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "process_order",
                "order_id": str(order_id),
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def sync_inventory():
    """
    Synchronize inventory with external systems.

    Performs periodic inventory synchronization to ensure stock levels
    are accurate across all systems.

    Example:
        >>> sync_inventory.delay()
    """
    start_time = time.time()
    logger.info("Starting inventory synchronization")

    try:
        from catalog.services.inventory_service import InventoryService

        # Check for low stock products
        low_stock_products = InventoryService.check_low_stock()

        duration = time.time() - start_time
        logger.info(
            f"Inventory sync completed: {len(low_stock_products)} low stock products, duration={duration:.2f}s",
            extra={
                "task": "sync_inventory",
                "low_stock_count": len(low_stock_products),
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {
            "low_stock_count": len(low_stock_products),
            "low_stock_products": low_stock_products,
        }

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Inventory sync failed: error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "sync_inventory",
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def generate_report(report_type, start_date=None, end_date=None, user_email=None):
    """
    Generate a report using ExportService and optionally email it to a user.

    Args:
        report_type (str): Type of report ('sales', 'inventory', 'users')
        start_date (str): Start date for report (ISO format, optional)
        end_date (str): End date for report (ISO format, optional)
        user_email (str): Email address to send report to (optional)

    Example:
        >>> generate_report.delay('sales', '2024-01-01', '2024-12-31', 'admin@example.com')
    """
    start_time = time.time()
    logger.info(f"Starting report generation: type={report_type}")

    try:
        from core.services.export_service import ExportService
        from datetime import datetime

        report_data = None

        if report_type == "sales":
            # Parse dates if provided
            start_dt = datetime.fromisoformat(start_date) if start_date else None
            end_dt = datetime.fromisoformat(end_date) if end_date else None

            # Generate sales report using ExportService
            report_data = ExportService.generate_sales_report(
                start_date=start_dt, end_date=end_dt, group_by="day"
            )
        elif report_type == "inventory":
            report_data = _generate_inventory_report()
        elif report_type == "users":
            report_data = _generate_users_report(start_date, end_date)
        else:
            raise ValueError(f"Unknown report type: {report_type}")

        # Send email if requested
        if user_email and report_data:
            _email_report(report_type, report_data, user_email)

        duration = time.time() - start_time
        logger.info(
            f"Report generated: type={report_type}, duration={duration:.2f}s",
            extra={
                "task": "generate_report",
                "report_type": report_type,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return report_data

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Report generation failed: type={report_type}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "generate_report",
                "report_type": report_type,
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def export_data(model_name, filters=None, user_email=None, fields=None):
    """
    Export data to CSV using ExportService and optionally email it to a user.

    Args:
        model_name (str): Model to export ('orders', 'products', 'customers')
        filters (dict): Filters to apply (optional)
        user_email (str): Email address to send export to (optional)
        fields (list): List of fields to include in export (optional)

    Example:
        >>> export_data.delay('orders', {'status': 'completed'}, 'admin@example.com')
    """
    start_time = time.time()
    logger.info(f"Starting data export: model={model_name}")

    try:
        from core.services.export_service import ExportService

        # Generate CSV using ExportService
        csv_buffer = ExportService.export_to_csv(
            model_name=model_name,
            filters=filters,
            fields=fields,
            user=None,  # Task runs in background, no user context
        )

        # Send email if requested
        if user_email:
            filename = (
                f"{model_name}_export_{timezone.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            ExportService.send_export_email(
                recipient_email=user_email,
                export_type=f"{model_name.capitalize()} Export",
                csv_data=csv_buffer,
                filename=filename,
            )

        duration = time.time() - start_time
        logger.info(
            f"Data export completed: model={model_name}, duration={duration:.2f}s",
            extra={
                "task": "export_data",
                "model_name": model_name,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {"success": True, "model": model_name}

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Data export failed: model={model_name}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "export_data",
                "model_name": model_name,
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def deliver_notification(notification_id):
    """
    Deliver a notification via multiple channels.

    Args:
        notification_id (str): Notification ID to deliver

    Example:
        >>> deliver_notification.delay('notification-uuid')
    """
    start_time = time.time()
    logger.info(f"Starting notification delivery: {notification_id}")

    try:
        from notifications.models import Notification
        from notifications.services.notification_service import NotificationService

        notification = Notification.objects.get(id=notification_id)

        # Deliver via WebSocket (real-time)
        NotificationService.send_to_user(
            user_id=notification.user.id, message=notification.message
        )

        # Mark as delivered
        notification.is_read = False  # Will be marked read when user opens it
        notification.save()

        duration = time.time() - start_time
        logger.info(
            f"Notification delivered: {notification_id}, duration={duration:.2f}s",
            extra={
                "task": "deliver_notification",
                "notification_id": str(notification_id),
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Notification delivery failed: {notification_id}, error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "deliver_notification",
                "notification_id": str(notification_id),
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


@shared_task
def cleanup_old_data():
    """
    Periodic task to cleanup old data for data retention compliance.

    Cleans up:
    - Old audit logs (>90 days)
    - Old email logs (>180 days)
    - Expired sessions
    - Old notifications (>30 days)

    Example:
        >>> cleanup_old_data.delay()
    """
    start_time = time.time()
    logger.info("Starting data cleanup")

    try:
        from core.models import AuditLog
        from mailing.models import EmailLog
        from notifications.models import Notification

        # Cleanup audit logs older than 90 days
        audit_cutoff = timezone.now() - timedelta(days=90)
        audit_deleted = AuditLog.objects.filter(timestamp__lt=audit_cutoff).delete()[0]

        # Cleanup email logs older than 180 days
        email_cutoff = timezone.now() - timedelta(days=180)
        email_deleted = EmailLog.objects.filter(created_at__lt=email_cutoff).delete()[0]

        # Cleanup old notifications (>30 days and read)
        notif_cutoff = timezone.now() - timedelta(days=30)
        notif_deleted = Notification.objects.filter(
            created_at__lt=notif_cutoff, is_read=True
        ).delete()[0]

        duration = time.time() - start_time
        logger.info(
            f"Data cleanup completed: audit={audit_deleted}, email={email_deleted}, "
            f"notifications={notif_deleted}, duration={duration:.2f}s",
            extra={
                "task": "cleanup_old_data",
                "audit_deleted": audit_deleted,
                "email_deleted": email_deleted,
                "notifications_deleted": notif_deleted,
                "duration_ms": duration * 1000,
                "success": True,
            },
        )

        return {
            "audit_logs_deleted": audit_deleted,
            "email_logs_deleted": email_deleted,
            "notifications_deleted": notif_deleted,
        }

    except Exception as e:
        duration = time.time() - start_time
        logger.error(
            f"Data cleanup failed: error={str(e)}, duration={duration:.2f}s",
            extra={
                "task": "cleanup_old_data",
                "duration_ms": duration * 1000,
                "error": str(e),
                "success": False,
            },
        )
        raise


# Helper functions


def _generate_sales_report(start_date, end_date):
    """Generate sales report."""
    from orders.models import Order
    from django.db.models import Sum, Count

    queryset = Order.objects.filter(status="paid")

    if start_date:
        queryset = queryset.filter(created_at__gte=start_date)
    if end_date:
        queryset = queryset.filter(created_at__lte=end_date)

    stats = queryset.aggregate(
        total_revenue=Sum("total"),
        total_orders=Count("id"),
        avg_order_value=Sum("total") / Count("id"),
    )

    return {
        "report_type": "sales",
        "start_date": start_date,
        "end_date": end_date,
        "stats": stats,
    }


def _generate_inventory_report():
    """Generate inventory report."""
    from catalog.models import Product

    products = Product.objects.filter(is_active=True).values(
        "id", "title", "quantity", "price"
    )

    return {
        "report_type": "inventory",
        "products": list(products),
        "total_products": products.count(),
    }


def _generate_users_report(start_date, end_date):
    """Generate users report."""
    from accounts.models import User

    queryset = User.objects.filter(is_active=True)

    if start_date:
        queryset = queryset.filter(date_joined__gte=start_date)
    if end_date:
        queryset = queryset.filter(date_joined__lte=end_date)

    return {
        "report_type": "users",
        "start_date": start_date,
        "end_date": end_date,
        "total_users": queryset.count(),
    }


def _export_orders(filters):
    """Export orders to CSV."""
    from orders.models import Order

    queryset = Order.objects.all()
    for key, value in filters.items():
        queryset = queryset.filter(**{key: value})

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Order ID", "User Email", "Status", "Total", "Created At"])

    for order in queryset:
        writer.writerow(
            [
                str(order.id),
                order.user.email,
                order.status,
                str(order.total),
                order.created_at.isoformat(),
            ]
        )

    return output.getvalue()


def _export_products(filters):
    """Export products to CSV."""
    from catalog.models import Product

    queryset = Product.objects.all()
    for key, value in filters.items():
        queryset = queryset.filter(**{key: value})

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Product ID", "Title", "Price", "Quantity", "Category"])

    for product in queryset:
        writer.writerow(
            [
                str(product.id),
                product.title,
                str(product.price),
                product.quantity,
                product.category.name if product.category else "",
            ]
        )

    return output.getvalue()


def _export_users(filters):
    """Export users to CSV."""
    from accounts.models import User

    queryset = User.objects.all()
    for key, value in filters.items():
        queryset = queryset.filter(**{key: value})

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["User ID", "Email", "First Name", "Last Name", "Date Joined"])

    for user in queryset:
        writer.writerow(
            [
                str(user.id),
                user.email,
                user.first_name,
                user.last_name,
                user.date_joined.isoformat(),
            ]
        )

    return output.getvalue()


def _email_report(report_type, report_data, user_email):
    """Email report to user."""
    subject = f"{report_type.capitalize()} Report - TechNova"
    body = f"Your {report_type} report is attached.\n\nReport Data:\n{report_data}"

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=(
            settings.DEFAULT_FROM_EMAIL
            if hasattr(settings, "DEFAULT_FROM_EMAIL")
            else "noreply@technova.com"
        ),
        to=[user_email],
    )
    email.send()


def _email_export(model_name, csv_data, user_email):
    """Email CSV export to user."""
    subject = f"{model_name.capitalize()} Export - TechNova"
    body = f"Your {model_name} data export is attached."

    email = EmailMessage(
        subject=subject,
        body=body,
        from_email=(
            settings.DEFAULT_FROM_EMAIL
            if hasattr(settings, "DEFAULT_FROM_EMAIL")
            else "noreply@technova.com"
        ),
        to=[user_email],
    )
    email.attach(f"{model_name}_export.csv", csv_data, "text/csv")
    email.send()
