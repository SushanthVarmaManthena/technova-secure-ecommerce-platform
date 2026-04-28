"""
Order service for TechNova e-commerce platform.
"""

import logging
from decimal import Decimal
from django.db import transaction
from django.db.models import Sum, F as models_F
from django.utils import timezone
from typing import Dict, List, Optional, Any

from ..models import Order, OrderItem, Coupon, Payment
from catalog.models import Product, ProductVariant
from core.utils import get_absolute_url

logger = logging.getLogger(__name__)


class OrderService:

    @staticmethod
    def get_user_orders(user) -> List[Order]:
        return (
            Order.objects.filter(user=user)
            .select_related("user")
            .prefetch_related("items__product")
        )

    @staticmethod
    def get_order_by_id(order_id: str, user=None) -> Optional[Order]:
        qs = Order.objects.select_related("user").prefetch_related("items__product")
        if user:
            return qs.filter(id=order_id, user=user).first()
        return qs.filter(id=order_id).first()

    @staticmethod
    def calculate_order_total(
        items: List[Dict],
        shipping_cost: Decimal = Decimal("0"),
        discount: Decimal = Decimal("0"),
    ) -> Dict[str, Decimal]:
        """
        Calculate subtotal, tax (10 %), shipping, discount, and total.
        """
        subtotal = Decimal("0")
        for item in items:
            price = Decimal(str(item.get("price", 0)))
            quantity = int(item.get("quantity", 1))
            subtotal += price * quantity

        tax = (subtotal * Decimal("0.10")).quantize(Decimal("0.01"))
        total = (subtotal + tax + shipping_cost - discount).quantize(Decimal("0.01"))
        total = max(total, Decimal("0.00"))

        return {
            "subtotal": subtotal.quantize(Decimal("0.01")),
            "tax": tax,
            "shipping": shipping_cost,
            "discount": discount.quantize(Decimal("0.01")),
            "total": total,
        }

    @staticmethod
    def _build_product_snapshot(product: Product) -> dict:
        """Build a serialisable snapshot of a product at purchase time."""
        default_variant = product.product_variants.filter(is_default=True).first()
        image_url = (
            get_absolute_url(default_variant.image.url)
            if (default_variant and default_variant.image)
            else None
        )

        return {
            "id": str(product.id),
            "title": product.title,
            "slug": product.slug,
            "description": product.description,
            "short_description": product.short_description,
            "price": str(product.price),
            "discounted_price": (
                str(product.discounted_price) if product.discounted_price else None
            ),
            "image": image_url,
            "sku": product.sku,
            "category": (
                {
                    "id": str(product.category.id),
                    "name": product.category.name,
                    "slug": product.category.slug,
                }
                if product.category
                else None
            ),
        }

    @staticmethod
    @transaction.atomic
    def create_order(
        user,
        items: List[Dict],
        shipping_address: Dict,
        payment_method: str,
        coupon_code: Optional[str] = None,
    ) -> Order:
        """
        Create a new order, validate stock, decrement inventory, and apply coupon.

        Raises:
            ValueError: if an item is out of stock or product not found.
        """
        shipping_cost = Decimal("10.00")

        # ── Validate products & stock before touching anything ──────────────
        resolved_items: List[Dict] = []
        for item_data in items:
            product_id = item_data.get("product_id")
            quantity = int(item_data.get("quantity", 1))

            try:
                product = Product.objects.select_for_update().get(
                    id=product_id, is_active=True
                )
            except Product.DoesNotExist:
                raise ValueError(f"Product {product_id} not found or inactive")

            if product.stock_quantity < quantity:
                raise ValueError(
                    f'Insufficient stock for "{product.title}". '
                    f"Available: {product.stock_quantity}, requested: {quantity}"
                )

            price = (
                product.discounted_price if product.discounted_price else product.price
            )
            resolved_items.append(
                {"product": product, "quantity": quantity, "price": price}
            )

        # ── Coupon validation ────────────────────────────────────────────────
        discount = Decimal("0")
        coupon: Optional[Coupon] = None
        if coupon_code:
            try:
                coupon = Coupon.objects.select_for_update().get(
                    code=coupon_code.upper()
                )
            except Coupon.DoesNotExist:
                raise ValueError(f'Coupon "{coupon_code}" does not exist')

            if not coupon.is_valid():
                raise ValueError(f'Coupon "{coupon_code}" is not valid or has expired')

        # ── Calculate totals ─────────────────────────────────────────────────
        raw_items = [
            {"price": str(i["price"]), "quantity": i["quantity"]}
            for i in resolved_items
        ]
        totals = OrderService.calculate_order_total(raw_items, shipping_cost)

        if coupon:
            if not coupon.can_be_used_for_order(totals["subtotal"]):
                raise ValueError(
                    f"Minimum order amount of ${coupon.min_order_amount} required for this coupon"
                )
            discount = coupon.calculate_discount(totals["subtotal"])
            totals = OrderService.calculate_order_total(
                raw_items, shipping_cost, discount
            )

        # ── Create Order ─────────────────────────────────────────────────────
        order = Order.objects.create(
            user=user,
            status="pending",
            subtotal=totals["subtotal"],
            tax=totals["tax"],
            shipping=totals["shipping"],
            total=totals["total"],
            payment_method=payment_method,
            shipping_address=shipping_address,
        )

        # ── Create OrderItems & decrement stock ──────────────────────────────
        for item in resolved_items:
            product = item["product"]
            quantity = item["quantity"]

            OrderItem.objects.create(
                order=order,
                product=product,
                quantity=quantity,
                price=item["price"],
                product_snapshot=OrderService._build_product_snapshot(product),
            )

            # Decrement stock atomically
            Product.objects.filter(pk=product.pk).update(
                stock_quantity=product.stock_quantity - quantity
            )

        # ── Redeem coupon ────────────────────────────────────────────────────
        if coupon and discount > 0:
            coupon.redeem()

        logger.info(
            f"Order created: {order.id} for user {user.email}",
            extra={"event_type": "order_created", "order_id": str(order.id)},
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Order Placed",
                message=f"Your order #{str(order.id)[:8].upper()} has been placed successfully.",
                notification_type="order",
            )
        except Exception as e:
            logger.warning(f"Could not send order placed notification: {e}")

        return order

    @staticmethod
    @transaction.atomic
    def confirm_payment(
        order_id,
        payment_intent_id: str,
        payment_method: str = "card",
    ) -> Optional[Order]:
        """
        Mark an order as paid and persist/update the Payment record.
        Idempotent — safe to call from both the webhook and the client confirm endpoint.
        """
        try:
            order = Order.objects.select_for_update().get(id=order_id)
        except Order.DoesNotExist:
            logger.error(f"confirm_payment: order {order_id} not found")
            return None

        if order.status != "pending":
            logger.info(
                f"confirm_payment: order {order_id} already {order.status}, skipping"
            )
            return order

        order.status = "paid"
        order.paid_at = timezone.now()
        order.payment_intent_id = payment_intent_id
        order.payment_method = payment_method
        order.save(
            update_fields=["status", "paid_at", "payment_intent_id", "payment_method"]
        )

        Payment.objects.update_or_create(
            payment_intent_id=payment_intent_id,
            defaults={
                "order": order,
                "amount": order.total,
                "currency": "usd",
                "status": Payment.STATUS_SUCCEEDED,
                "payment_method": payment_method,
            },
        )

        logger.info(
            f"Order {order_id} confirmed as paid",
            extra={
                "event_type": "order_paid",
                "order_id": str(order_id),
                "payment_intent_id": payment_intent_id,
            },
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=order.user,
                title="Payment Confirmed",
                message=f"Payment for order #{str(order.id)[:8].upper()} has been confirmed.",
                notification_type="order",
            )
        except Exception as e:
            logger.warning(f"Could not send payment confirmed notification: {e}")

        return order

    @staticmethod
    def update_order_status(order_id: str, new_status: str) -> Optional[Order]:
        """
        Update order status with valid-transition enforcement.
        Also updates the linked Payment record when transitioning to refunded.
        """
        valid_statuses = [
            "pending",
            "paid",
            "processing",
            "shipped",
            "delivered",
            "cancelled",
            "refunded",
        ]
        if new_status not in valid_statuses:
            logger.warning(f'update_order_status: invalid status "{new_status}"')
            return None

        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            logger.error(f"update_order_status: order {order_id} not found")
            return None

        order.status = new_status

        if new_status == "paid" and not order.paid_at:
            order.paid_at = timezone.now()

        order.save(update_fields=["status", "paid_at", "updated_at"])

        # Keep Payment record in sync
        if new_status == "refunded":
            Payment.objects.filter(order=order).update(status=Payment.STATUS_REFUNDED)

        logger.info(f"Order {order.id} status → {new_status}")

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=order.user,
                title="Order Update",
                message=f"Your order #{str(order.id)[:8].upper()} status has been updated to {new_status}.",
                notification_type="order",
            )
        except Exception as e:
            logger.warning(f"Could not send order status notification: {e}")

        return order

    @staticmethod
    def add_tracking_number(order_id: str, tracking_number: str) -> Optional[Order]:
        """Add a tracking number and automatically advance status to shipped."""
        try:
            order = Order.objects.get(id=order_id)
        except Order.DoesNotExist:
            logger.error(f"add_tracking_number: order {order_id} not found")
            return None

        order.tracking_number = tracking_number
        if order.status in ("pending", "paid", "processing"):
            order.status = "shipped"
        order.save(update_fields=["tracking_number", "status", "updated_at"])

        logger.info(f"Tracking {tracking_number} added to order {order.id}")

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=order.user,
                title="Order Shipped",
                message=f"Your order #{str(order.id)[:8].upper()} has been shipped. Tracking: {tracking_number}",
                notification_type="order",
            )
        except Exception as e:
            logger.warning(f"Could not send order shipped notification: {e}")

        return order

    @staticmethod
    @transaction.atomic
    def cancel_order(order_id: str, user) -> Optional[Order]:
        """
        Cancel an order:
        - Validates the order belongs to the user and is cancellable.
        - Restores product stock for every line item.
        - Cancels the Stripe PaymentIntent if one exists and the order is still pending.
        - Updates the Payment record status to cancelled.
        """
        import stripe
        from django.conf import settings

        stripe.api_key = getattr(settings, "STRIPE_SECRET_KEY", None)

        try:
            order = (
                Order.objects.select_for_update()
                .prefetch_related("items__product")
                .get(id=order_id, user=user)
            )
        except Order.DoesNotExist:
            logger.error(
                f"cancel_order: order {order_id} not found for user {user.email}"
            )
            return None

        if not order.can_be_cancelled():
            logger.warning(
                f'cancel_order: order {order_id} in status "{order.status}" cannot be cancelled'
            )
            return None

        # ── Restore inventory ────────────────────────────────────────────────
        for item in order.items.all():
            Product.objects.filter(pk=item.product_id).update(
                stock_quantity=models_F("stock_quantity") + item.quantity
            )

        # ── Cancel Stripe PaymentIntent if still pending ─────────────────────
        if order.payment_intent_id and order.status == "pending":
            try:
                stripe.PaymentIntent.cancel(order.payment_intent_id)
                logger.info(f"Stripe PaymentIntent {order.payment_intent_id} cancelled")
            except stripe.error.InvalidRequestError as e:
                # Already cancelled / succeeded — log and continue
                logger.warning(
                    f"Could not cancel PaymentIntent {order.payment_intent_id}: {e}"
                )
            except stripe.error.StripeError as e:
                logger.error(f"Stripe error cancelling PaymentIntent: {e}")

        # ── Update Payment record ────────────────────────────────────────────
        Payment.objects.filter(order=order).update(status=Payment.STATUS_CANCELLED)

        order.status = "cancelled"
        order.save(update_fields=["status", "updated_at"])

        logger.info(
            f"Order {order_id} cancelled by user {user.email}",
            extra={"event_type": "order_cancelled", "order_id": str(order_id)},
        )

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Order Cancelled",
                message=f"Your order #{str(order.id)[:8].upper()} has been cancelled.",
                notification_type="order",
            )
        except Exception as e:
            logger.warning(f"Could not send order cancelled notification: {e}")

        return order

    @staticmethod
    def get_all_orders(filters: Optional[Dict] = None) -> List[Order]:
        qs = Order.objects.select_related("user").prefetch_related("items__product")

        if filters:
            if filters.get("status"):
                qs = qs.filter(status=filters["status"])
            if filters.get("date_from"):
                qs = qs.filter(created_at__gte=filters["date_from"])
            if filters.get("date_to"):
                qs = qs.filter(created_at__lte=filters["date_to"])
            if filters.get("user_id"):
                qs = qs.filter(user_id=filters["user_id"])

        return list(qs)

    @staticmethod
    def get_order_stats() -> Dict[str, Any]:
        counts = {
            s: Order.objects.filter(status=s).count()
            for s in (
                "pending",
                "processing",
                "shipped",
                "delivered",
                "cancelled",
                "refunded",
            )
        }
        revenue = Order.objects.filter(
            status__in=["paid", "processing", "shipped", "delivered"]
        ).aggregate(total=Sum("total"))["total"] or Decimal("0")
        return {
            "total_orders": Order.objects.count(),
            **{f"{s}_orders": c for s, c in counts.items()},
            "total_revenue": float(revenue),
        }
