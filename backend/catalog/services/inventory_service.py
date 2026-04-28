"""
Inventory service for TechNova e-commerce platform.

This module provides inventory management including availability checks,
reservation, release, and low stock notifications.
"""

import logging
from django.db import transaction
from django.core.mail import send_mail
from django.conf import settings
from core.logging import log_service_call
from core.exceptions import BusinessLogicError, NotFoundError
from ..models import Product

logger = logging.getLogger(__name__)


class InventoryService:
    """
    Service for managing product inventory.

    Provides methods for checking availability, reserving inventory,
    releasing inventory, and monitoring low stock levels.
    """

    LOW_STOCK_THRESHOLD = 10

    @staticmethod
    @log_service_call
    def check_availability(product_id, quantity):
        """
        Check if sufficient inventory is available.

        Args:
            product_id (UUID): Product ID
            quantity (int): Requested quantity

        Returns:
            dict: Availability status with available quantity

        Raises:
            NotFoundError: If product not found

        Example:
            >>> result = InventoryService.check_availability(
            ...     product_id='uuid',
            ...     quantity=5
            ... )
            >>> if result['available']:
            ...     print(f"Available: {result['quantity']}")
        """
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(f"Product {product_id} not found")

        available = product.quantity >= quantity

        return {
            "available": available,
            "quantity": product.quantity,
            "requested": quantity,
            "product_id": str(product_id),
            "product_title": product.title,
        }

    @staticmethod
    @log_service_call
    @transaction.atomic
    def reserve_inventory(product_id, quantity):
        """
        Reserve inventory with database locking.

        Uses select_for_update to prevent race conditions when
        multiple orders are placed simultaneously.

        Args:
            product_id (UUID): Product ID
            quantity (int): Quantity to reserve

        Returns:
            dict: Reservation result

        Raises:
            NotFoundError: If product not found
            BusinessLogicError: If insufficient inventory

        Example:
            >>> result = InventoryService.reserve_inventory(
            ...     product_id='uuid',
            ...     quantity=3
            ... )
        """
        try:
            # Lock the row for update
            product = Product.objects.select_for_update().get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(f"Product {product_id} not found")

        if product.quantity < quantity:
            raise BusinessLogicError(
                f"Insufficient inventory for {product.title}. "
                f"Available: {product.quantity}, Requested: {quantity}"
            )

        # Reserve inventory
        product.reserve_inventory(quantity)

        logger.info(
            f"Inventory reserved: {quantity} units of {product.title}",
            extra={
                "event_type": "inventory_reserved",
                "product_id": str(product_id),
                "quantity": quantity,
                "remaining": product.quantity,
            },
        )

        # Check if low stock after reservation
        if product.is_low_stock(InventoryService.LOW_STOCK_THRESHOLD):
            InventoryService._notify_low_stock(product)

        return {
            "success": True,
            "product_id": str(product_id),
            "reserved": quantity,
            "remaining": product.quantity,
        }

    @staticmethod
    @log_service_call
    @transaction.atomic
    def release_inventory(product_id, quantity):
        """
        Release reserved inventory (e.g., on order cancellation).

        Args:
            product_id (UUID): Product ID
            quantity (int): Quantity to release

        Returns:
            dict: Release result

        Raises:
            NotFoundError: If product not found

        Example:
            >>> result = InventoryService.release_inventory(
            ...     product_id='uuid',
            ...     quantity=3
            ... )
        """
        try:
            product = Product.objects.select_for_update().get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(f"Product {product_id} not found")

        # Release inventory
        product.release_inventory(quantity)

        logger.info(
            f"Inventory released: {quantity} units of {product.title}",
            extra={
                "event_type": "inventory_released",
                "product_id": str(product_id),
                "quantity": quantity,
                "new_quantity": product.quantity,
            },
        )

        return {
            "success": True,
            "product_id": str(product_id),
            "released": quantity,
            "new_quantity": product.quantity,
        }

    @staticmethod
    @log_service_call
    def check_low_stock(threshold=None):
        """
        Check for products with low inventory and notify administrators.

        Args:
            threshold (int): Low stock threshold (optional, defaults to class constant)

        Returns:
            list: List of low stock products

        Example:
            >>> low_stock_products = InventoryService.check_low_stock(threshold=5)
            >>> for product in low_stock_products:
            ...     print(f"{product['title']}: {product['quantity']} remaining")
        """
        if threshold is None:
            threshold = InventoryService.LOW_STOCK_THRESHOLD

        low_stock_products = Product.objects.filter(
            quantity__lte=threshold, is_active=True
        ).values("id", "title", "slug", "quantity")

        low_stock_list = list(low_stock_products)

        if low_stock_list:
            logger.warning(
                f"Found {len(low_stock_list)} products with low stock",
                extra={
                    "event_type": "low_stock_check",
                    "count": len(low_stock_list),
                    "threshold": threshold,
                },
            )

            # Send notification to admins
            InventoryService._notify_low_stock_batch(low_stock_list, threshold)

        return low_stock_list

    @staticmethod
    def _notify_low_stock(product):
        """
        Send low stock notification for a single product.

        Args:
            product (Product): Product instance
        """
        subject = f"Low Stock Alert: {product.title}"
        message = (
            f"Product '{product.title}' is running low on inventory.\n\n"
            f"Current quantity: {product.quantity}\n"
            f"Threshold: {InventoryService.LOW_STOCK_THRESHOLD}\n\n"
            f"Please restock soon to avoid stockouts."
        )

        # Get admin emails
        admin_emails = InventoryService._get_admin_emails()

        if admin_emails:
            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=(
                        settings.DEFAULT_FROM_EMAIL
                        if hasattr(settings, "DEFAULT_FROM_EMAIL")
                        else "noreply@technova.com"
                    ),
                    recipient_list=admin_emails,
                    fail_silently=True,
                )

                logger.info(
                    f"Low stock notification sent for {product.title}",
                    extra={
                        "event_type": "low_stock_notification",
                        "product_id": str(product.id),
                        "quantity": product.quantity,
                    },
                )
            except Exception as e:
                logger.error(f"Failed to send low stock notification: {e}")

    @staticmethod
    def _notify_low_stock_batch(products, threshold):
        """
        Send batch low stock notification for multiple products.

        Args:
            products (list): List of product dicts
            threshold (int): Low stock threshold
        """
        subject = f"Low Stock Alert: {len(products)} Products"

        product_list = "\n".join(
            [f"- {p['title']}: {p['quantity']} units remaining" for p in products]
        )

        message = (
            f"{len(products)} products are running low on inventory.\n\n"
            f"Threshold: {threshold}\n\n"
            f"Products:\n{product_list}\n\n"
            f"Please review and restock as needed."
        )

        # Get admin emails
        admin_emails = InventoryService._get_admin_emails()

        if admin_emails:
            try:
                send_mail(
                    subject=subject,
                    message=message,
                    from_email=(
                        settings.DEFAULT_FROM_EMAIL
                        if hasattr(settings, "DEFAULT_FROM_EMAIL")
                        else "noreply@technova.com"
                    ),
                    recipient_list=admin_emails,
                    fail_silently=True,
                )

                logger.info(
                    f"Batch low stock notification sent for {len(products)} products",
                    extra={
                        "event_type": "low_stock_batch_notification",
                        "count": len(products),
                    },
                )
            except Exception as e:
                logger.error(f"Failed to send batch low stock notification: {e}")

    @staticmethod
    def _get_admin_emails():
        """
        Get list of admin email addresses.

        Returns:
            list: List of admin email addresses
        """
        from accounts.models import User

        # Get superuser emails
        admin_users = User.objects.filter(is_superuser=True, is_active=True)
        return [user.email for user in admin_users if user.email]

    @staticmethod
    @log_service_call
    def bulk_update_inventory(updates):
        """
        Bulk update inventory for multiple products.

        Args:
            updates (list): List of dicts with 'product_id' and 'quantity'

        Returns:
            dict: Update results

        Example:
            >>> updates = [
            ...     {'product_id': 'uuid-1', 'quantity': 100},
            ...     {'product_id': 'uuid-2', 'quantity': 50}
            ... ]
            >>> result = InventoryService.bulk_update_inventory(updates)
        """
        success_count = 0
        failed_count = 0
        errors = []

        for update in updates:
            try:
                product = Product.objects.get(id=update["product_id"])
                product.quantity = update["quantity"]
                product.save()
                success_count += 1
            except Product.DoesNotExist:
                failed_count += 1
                errors.append(f"Product {update['product_id']} not found")
            except Exception as e:
                failed_count += 1
                errors.append(f"Error updating {update['product_id']}: {str(e)}")

        logger.info(
            f"Bulk inventory update: {success_count} success, {failed_count} failed",
            extra={
                "event_type": "bulk_inventory_update",
                "success_count": success_count,
                "failed_count": failed_count,
            },
        )

        return {
            "success_count": success_count,
            "failed_count": failed_count,
            "errors": errors,
        }
