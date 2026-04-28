"""
Data export and reporting service.

This module provides functionality for exporting data to various formats
and generating business reports with aggregations.
"""

import csv
import io
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from django.db.models import Sum, Count, Avg, Q
from django.utils import timezone
from django.core.mail import EmailMessage
from django.conf import settings

from core.logging import log_service_call, AuditLogger, get_host_ip_address
from orders.models import Order, OrderItem
from catalog.models import Product
from accounts.models import User


class ExportService:
    """
    Service for data export and report generation.

    Provides methods for exporting data to CSV format and generating
    business reports with aggregations. Supports permission checks
    and email notifications for large exports.
    """

    @staticmethod
    @log_service_call
    def export_to_csv(
        model_name: str,
        filters: Optional[Dict[str, Any]] = None,
        fields: Optional[List[str]] = None,
        user: Optional[User] = None,
    ) -> io.StringIO:
        """
        Export data to CSV format.

        Args:
            model_name: Name of the model to export ('orders', 'products', 'customers')
            filters: Optional dictionary of filter conditions
            fields: Optional list of field names to include in export
            user: User requesting the export (for permission checks)

        Returns:
            StringIO: CSV data as a string buffer

        Raises:
            ValueError: If model_name is not supported
            PermissionError: If user lacks export permissions

        Example:
            >>> csv_data = ExportService.export_to_csv(
            ...     'orders',
            ...     filters={'status': 'completed'},
            ...     fields=['id', 'total_amount', 'created_at'],
            ...     user=request.user
            ... )
        """
        # Check permissions
        if user and not user.has_perm("core.can_export_data"):
            AuditLogger.log_security_event(
                "export_permission_denied", user=user, details={"model": model_name}
            )
            raise PermissionError(f"User {user.email} lacks export permissions")

        # Get queryset based on model
        if model_name == "orders":
            queryset = Order.objects.all()
            default_fields = [
                "id",
                "user__email",
                "status",
                "total_amount",
                "created_at",
            ]
        elif model_name == "products":
            queryset = Product.objects.all()
            default_fields = [
                "id",
                "name",
                "sku",
                "price",
                "stock_quantity",
                "is_active",
            ]
        elif model_name == "customers":
            queryset = User.objects.filter(is_staff=False)
            default_fields = ["id", "email", "first_name", "last_name", "date_joined"]
        else:
            raise ValueError(f"Unsupported model: {model_name}")

        # Apply filters
        if filters:
            queryset = queryset.filter(**filters)

        # Use provided fields or defaults
        export_fields = fields or default_fields

        # Create CSV
        output = io.StringIO()
        writer = csv.writer(output)

        # Write header
        writer.writerow(export_fields)

        # Write data rows
        for obj in queryset.values(*export_fields):
            writer.writerow([obj.get(field, "") for field in export_fields])

        # Log export
        AuditLogger.log_data_access(
            user=user,
            resource_type="export",
            resource_id=model_name,
            action="create",
            ip_address=get_host_ip_address(),
            user_agent="internal",
            details={
                "model": model_name,
                "record_count": queryset.count(),
                "filters": filters,
            },
        )

        output.seek(0)
        return output

    @staticmethod
    @log_service_call
    def generate_sales_report(
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
        group_by: str = "day",
    ) -> Dict[str, Any]:
        """
        Generate sales report with aggregations.

        Args:
            start_date: Start date for report (defaults to 30 days ago)
            end_date: End date for report (defaults to now)
            group_by: Grouping period ('day', 'week', 'month')

        Returns:
            Dictionary containing sales metrics and aggregations

        Example:
            >>> report = ExportService.generate_sales_report(
            ...     start_date=datetime(2024, 1, 1),
            ...     end_date=datetime(2024, 1, 31),
            ...     group_by='day'
            ... )
            >>> print(report['total_revenue'])
            15000.00
        """
        # Default date range
        if not end_date:
            end_date = timezone.now()
        if not start_date:
            start_date = end_date - timedelta(days=30)

        # Get orders in date range
        orders = Order.objects.filter(
            created_at__gte=start_date,
            created_at__lte=end_date,
            status__in=["completed", "shipped", "delivered"],
        )

        # Calculate aggregations
        aggregations = orders.aggregate(
            total_revenue=Sum("total_amount"),
            total_orders=Count("id"),
            average_order_value=Avg("total_amount"),
            total_items_sold=Sum("items__quantity"),
        )

        # Top products
        top_products = (
            OrderItem.objects.filter(order__in=orders)
            .values("product_name")
            .annotate(quantity_sold=Sum("quantity"), revenue=Sum("subtotal"))
            .order_by("-revenue")[:10]
        )

        # Customer metrics
        unique_customers = orders.values("user").distinct().count()
        repeat_customers = (
            orders.values("user")
            .annotate(order_count=Count("id"))
            .filter(order_count__gt=1)
            .count()
        )

        # Status breakdown
        status_breakdown = orders.values("status").annotate(
            count=Count("id"), revenue=Sum("total_amount")
        )

        report = {
            "period": {
                "start_date": start_date.isoformat(),
                "end_date": end_date.isoformat(),
                "group_by": group_by,
            },
            "summary": {
                "total_revenue": float(aggregations["total_revenue"] or 0),
                "total_orders": aggregations["total_orders"],
                "average_order_value": float(aggregations["average_order_value"] or 0),
                "total_items_sold": aggregations["total_items_sold"] or 0,
                "unique_customers": unique_customers,
                "repeat_customers": repeat_customers,
                "repeat_customer_rate": (
                    (repeat_customers / unique_customers * 100)
                    if unique_customers > 0
                    else 0
                ),
            },
            "top_products": list(top_products),
            "status_breakdown": list(status_breakdown),
            "generated_at": timezone.now().isoformat(),
        }

        return report

    @staticmethod
    @log_service_call
    def send_export_email(
        recipient_email: str, export_type: str, csv_data: io.StringIO, filename: str
    ) -> None:
        """
        Send export data via email.

        Args:
            recipient_email: Email address to send export to
            export_type: Type of export (for email subject)
            csv_data: CSV data as StringIO buffer
            filename: Filename for the attachment

        Example:
            >>> csv_data = ExportService.export_to_csv('orders')
            >>> ExportService.send_export_email(
            ...     'admin@example.com',
            ...     'Orders Export',
            ...     csv_data,
            ...     'orders_export.csv'
            ... )
        """
        subject = f'{export_type} - {datetime.now().strftime("%Y-%m-%d")}'
        body = f"""
        Your {export_type.lower()} is ready.
        
        The export was generated on {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}.
        Please find the CSV file attached.
        
        This is an automated message. Please do not reply.
        """

        email = EmailMessage(
            subject=subject,
            body=body,
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient_email],
        )

        # Attach CSV
        email.attach(filename, csv_data.getvalue(), "text/csv")
        email.send()
