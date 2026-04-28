"""
Payment service for TechNova e-commerce platform.

Stripe payment integration: intent creation, confirmation, webhook handling,
and refunds — all with persistent Payment records.
"""

import logging
import stripe
from decimal import Decimal
from django.conf import settings
from django.db import transaction
from django.utils import timezone

from core.logging import log_service_call
from core.exceptions import ValidationError, BusinessLogicError
from ..models import Order, Payment

logger = logging.getLogger(__name__)

stripe.api_key = getattr(settings, "STRIPE_SECRET_KEY", None)


class PaymentService:

    # ── Intent creation ──────────────────────────────────────────────────────

    @staticmethod
    @log_service_call
    def create_payment_intent(order: Order, idempotency_key: str = None) -> dict:
        """
        Create a Stripe PaymentIntent for a pending order and persist a
        Payment record in STATUS_PENDING.

        Returns:
            {payment_intent_id, client_secret, amount (cents), currency}
        """
        if order.status != "pending":
            raise BusinessLogicError(
                f"Cannot create payment intent for order with status: {order.status}"
            )

        amount_cents = int(order.total * 100)

        intent_params = {
            "amount": amount_cents,
            "currency": "usd",
            "payment_method_types": ["card"],
            "description": f"Order {order.id}",
            "metadata": {
                "order_id": str(order.id),
                "user_id": str(order.user.id),
                "user_email": order.user.email,
            },
        }

        try:
            if idempotency_key:
                payment_intent = stripe.PaymentIntent.create(
                    **intent_params,
                    idempotency_key=idempotency_key,
                )
            else:
                payment_intent = stripe.PaymentIntent.create(**intent_params)
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error creating payment intent for order {order.id}: {e}",
                extra={"event_type": "payment_intent_error", "order_id": str(order.id)},
            )
            raise BusinessLogicError(f"Payment error: {e}")

        # Persist intent ID on the order
        order.payment_intent_id = payment_intent.id
        order.save(update_fields=["payment_intent_id"])

        # Create / update the Payment record
        Payment.objects.update_or_create(
            payment_intent_id=payment_intent.id,
            defaults={
                "order": order,
                "amount": order.total,
                "currency": "usd",
                "status": Payment.STATUS_PENDING,
                "metadata": dict(payment_intent.metadata or {}),
            },
        )

        logger.info(
            f"PaymentIntent {payment_intent.id} created for order {order.id}",
            extra={
                "event_type": "payment_intent_created",
                "order_id": str(order.id),
                "payment_intent_id": payment_intent.id,
                "amount_cents": amount_cents,
            },
        )

        return {
            "payment_intent_id": payment_intent.id,
            "client_secret": payment_intent.client_secret,
            "amount": amount_cents,
            "currency": "usd",
        }

    # ── Client-side confirmation ─────────────────────────────────────────────

    @staticmethod
    @log_service_call
    def confirm_payment(payment_intent_id: str) -> dict:
        """
        Retrieve a PaymentIntent from Stripe and verify it succeeded.
        Raises BusinessLogicError if the payment has not succeeded.

        Returns Stripe intent details (used by the view before calling
        OrderService.confirm_payment).
        """
        try:
            intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        except stripe.error.StripeError as e:
            logger.error(f"Stripe error retrieving intent {payment_intent_id}: {e}")
            raise BusinessLogicError(f"Payment confirmation error: {e}")

        if intent.status != "succeeded":
            raise BusinessLogicError(
                f"Payment not successful. Stripe status: {intent.status}"
            )

        logger.info(
            f"PaymentIntent {payment_intent_id} confirmed as succeeded",
            extra={
                "event_type": "payment_confirmed",
                "payment_intent_id": payment_intent_id,
            },
        )

        return {
            "payment_intent_id": intent.id,
            "status": intent.status,
            "amount": intent.amount,
            "currency": intent.currency,
            "payment_method": intent.payment_method,
        }

    # ── Webhook ──────────────────────────────────────────────────────────────

    @staticmethod
    def verify_webhook_signature(
        payload: bytes, signature: str, webhook_secret: str
    ) -> bool:
        """
        Verify the Stripe-Signature header.  Raises ValidationError on failure.
        """
        try:
            stripe.Webhook.construct_event(payload, signature, webhook_secret)
            return True
        except stripe.error.SignatureVerificationError as e:
            logger.warning(f"Invalid webhook signature: {e}")
            raise ValidationError("Invalid webhook signature")

    @staticmethod
    @log_service_call
    def handle_webhook_event(event_type: str, event_data: dict) -> dict:
        """
        Dispatch a Stripe webhook event to the appropriate handler.
        """
        logger.info(
            f"Webhook received: {event_type}",
            extra={"event_type": "webhook_received", "stripe_event_type": event_type},
        )

        handlers = {
            "payment_intent.succeeded": PaymentService._handle_payment_succeeded,
            "payment_intent.payment_failed": PaymentService._handle_payment_failed,
            "payment_intent.canceled": PaymentService._handle_payment_canceled,
            "charge.refunded": PaymentService._handle_charge_refunded,
        }

        handler = handlers.get(event_type)
        if handler:
            return handler(event_data)

        logger.info(f"Unhandled webhook event type: {event_type}")
        return {"status": "ignored", "event_type": event_type}

    # ── Webhook handlers ─────────────────────────────────────────────────────

    @staticmethod
    @transaction.atomic
    def _handle_payment_succeeded(payment_intent: dict) -> dict:
        """
        payment_intent.succeeded — mark the order as paid.
        """
        payment_intent_id = payment_intent["id"]
        order_id = payment_intent.get("metadata", {}).get("order_id")

        if not order_id:
            logger.warning(f"No order_id in metadata for intent {payment_intent_id}")
            return {"status": "error", "message": "No order_id in metadata"}

        try:
            order = Order.objects.select_for_update().get(id=order_id)
        except Order.DoesNotExist:
            logger.error(f"Order {order_id} not found for intent {payment_intent_id}")
            return {"status": "error", "message": "Order not found"}

        if order.status != "pending":
            logger.info(f"Order {order_id} already {order.status}, skipping")
            return {"status": "already_processed", "order_id": str(order_id)}

        # Determine payment method type from the intent
        pm_types = payment_intent.get("payment_method_types", ["card"])
        payment_method = pm_types[0] if pm_types else "card"

        from .order_service import OrderService

        OrderService.confirm_payment(
            order_id=order.id,
            payment_intent_id=payment_intent_id,
            payment_method=payment_method,
        )

        logger.info(
            f"Order {order_id} paid via webhook",
            extra={
                "event_type": "webhook_payment_succeeded",
                "order_id": str(order_id),
                "payment_intent_id": payment_intent_id,
            },
        )
        return {"status": "success", "order_id": str(order_id)}

    @staticmethod
    @transaction.atomic
    def _handle_payment_failed(payment_intent: dict) -> dict:
        """
        payment_intent.payment_failed — record the failure on the Payment row
        and send a notification to the customer.
        """
        payment_intent_id = payment_intent["id"]
        order_id = payment_intent.get("metadata", {}).get("order_id")
        failure_message = (payment_intent.get("last_payment_error") or {}).get(
            "message"
        ) or "Payment failed"

        logger.warning(
            f"Payment failed for order {order_id}: {failure_message}",
            extra={
                "event_type": "webhook_payment_failed",
                "order_id": str(order_id) if order_id else None,
                "payment_intent_id": payment_intent_id,
                "failure_message": failure_message,
            },
        )

        # Update Payment record
        updated = Payment.objects.filter(payment_intent_id=payment_intent_id).update(
            status=Payment.STATUS_FAILED,
            failure_message=failure_message,
        )

        if not updated:
            # Payment record may not exist yet if intent was created outside our flow
            if order_id:
                try:
                    order = Order.objects.get(id=order_id)
                    Payment.objects.update_or_create(
                        payment_intent_id=payment_intent_id,
                        defaults={
                            "order": order,
                            "amount": order.total,
                            "currency": payment_intent.get("currency", "usd"),
                            "status": Payment.STATUS_FAILED,
                            "failure_message": failure_message,
                        },
                    )
                except Order.DoesNotExist:
                    pass

        # Notify the customer via the mailing service
        if order_id:
            try:
                from mailing.tasks import send_payment_failed_email

                send_payment_failed_email.delay(
                    order_id=str(order_id),
                    failure_message=failure_message,
                )
            except Exception as e:
                logger.warning(f"Could not queue payment-failed email: {e}")

            try:
                order = Order.objects.filter(id=order_id).select_related("user").first()
                if order:
                    from notifications.services.notification_service import (
                        NotificationService,
                    )

                    NotificationService.create_notification(
                        user=order.user,
                        title="Payment Failed",
                        message=f"Payment for order #{str(order.id)[:8].upper()} failed. {failure_message}",
                        notification_type="order",
                    )
            except Exception as e:
                logger.warning(f"Could not send payment failed notification: {e}")

        return {
            "status": "payment_failed",
            "order_id": str(order_id) if order_id else None,
            "failure_message": failure_message,
        }

    @staticmethod
    @transaction.atomic
    def _handle_payment_canceled(payment_intent: dict) -> dict:
        """
        payment_intent.canceled — mark the Payment record as cancelled and,
        if the order is still pending, cancel it and restore stock.
        """
        payment_intent_id = payment_intent["id"]
        order_id = payment_intent.get("metadata", {}).get("order_id")

        logger.info(
            f"PaymentIntent {payment_intent_id} cancelled (order {order_id})",
            extra={
                "event_type": "webhook_payment_canceled",
                "order_id": str(order_id) if order_id else None,
                "payment_intent_id": payment_intent_id,
            },
        )

        # Update Payment record
        Payment.objects.filter(payment_intent_id=payment_intent_id).update(
            status=Payment.STATUS_CANCELLED,
        )

        if order_id:
            try:
                order = Order.objects.select_for_update().get(id=order_id)
            except Order.DoesNotExist:
                return {"status": "error", "message": "Order not found"}

            if order.status == "pending":
                # Restore stock for each line item
                from django.db.models import F

                for item in order.items.select_related("product").all():
                    from catalog.models import Product

                    Product.objects.filter(pk=item.product_id).update(
                        stock_quantity=F("stock_quantity") + item.quantity
                    )

                order.status = "cancelled"
                order.save(update_fields=["status", "updated_at"])

                logger.info(
                    f"Order {order_id} cancelled via webhook (intent cancelled)"
                )

        return {
            "status": "payment_canceled",
            "order_id": str(order_id) if order_id else None,
        }

    @staticmethod
    @transaction.atomic
    def _handle_charge_refunded(charge: dict) -> dict:
        """
        charge.refunded — sync refund amounts from Stripe back to our Payment record.
        Handles both full and partial refunds.
        """
        payment_intent_id = charge.get("payment_intent")
        if not payment_intent_id:
            return {"status": "ignored", "reason": "no payment_intent on charge"}

        amount_refunded_cents = charge.get("amount_refunded", 0)
        amount_refunded = Decimal(amount_refunded_cents) / 100
        fully_refunded = charge.get("refunded", False)

        # Grab the latest refund ID from the charge's refunds list
        refunds_data = charge.get("refunds", {}).get("data", [])
        latest_refund_id = refunds_data[0]["id"] if refunds_data else None

        new_status = (
            Payment.STATUS_REFUNDED
            if fully_refunded
            else Payment.STATUS_PARTIALLY_REFUNDED
        )

        updated = Payment.objects.filter(payment_intent_id=payment_intent_id).update(
            refunded_amount=amount_refunded,
            status=new_status,
            **({"refund_id": latest_refund_id} if latest_refund_id else {}),
        )

        if updated:
            # Also flip the order status if fully refunded
            if fully_refunded:
                Order.objects.filter(payment_intent_id=payment_intent_id).update(
                    status="refunded",
                )

        logger.info(
            f"Charge refunded: intent={payment_intent_id} "
            f"refunded={amount_refunded} fully={fully_refunded}",
            extra={"event_type": "webhook_charge_refunded"},
        )

        if updated:
            try:
                order = (
                    Order.objects.filter(payment_intent_id=payment_intent_id)
                    .select_related("user")
                    .first()
                )
                if order:
                    from notifications.services.notification_service import (
                        NotificationService,
                    )

                    label = (
                        "Refund Processed"
                        if fully_refunded
                        else "Partial Refund Processed"
                    )
                    NotificationService.create_notification(
                        user=order.user,
                        title=label,
                        message=f"${amount_refunded} has been refunded for order #{str(order.id)[:8].upper()}.",
                        notification_type="order",
                    )
            except Exception as e:
                logger.warning(f"Could not send refund notification: {e}")

        return {
            "status": "refund_synced",
            "payment_intent_id": payment_intent_id,
            "refunded_amount": str(amount_refunded),
            "fully_refunded": fully_refunded,
        }

    # ── Refund ───────────────────────────────────────────────────────────────

    @staticmethod
    @log_service_call
    def refund_payment(
        payment_intent_id: str,
        amount: int = None,
        reason: str = None,
    ) -> dict:
        """
        Issue a Stripe refund (full or partial) and update the Payment record.

        Args:
            payment_intent_id: Stripe PaymentIntent ID
            amount: Amount in cents to refund. Omit for full refund.
            reason: One of 'duplicate', 'fraudulent', 'requested_by_customer'

        Returns:
            {refund_id, payment_intent_id, amount (cents), status}
        """
        # Guard: check our Payment record first
        try:
            payment = Payment.objects.get(payment_intent_id=payment_intent_id)
        except Payment.DoesNotExist:
            raise BusinessLogicError(
                f"No payment record found for intent {payment_intent_id}"
            )

        if not payment.is_refundable:
            raise BusinessLogicError(
                f"Payment {payment_intent_id} is not refundable (status: {payment.status})"
            )

        refund_params: dict = {"payment_intent": payment_intent_id}
        if amount:
            refund_params["amount"] = amount
        if reason:
            refund_params["reason"] = reason

        try:
            refund = stripe.Refund.create(**refund_params)
        except stripe.error.StripeError as e:
            logger.error(
                f"Stripe error creating refund for intent {payment_intent_id}: {e}",
                extra={
                    "event_type": "refund_error",
                    "payment_intent_id": payment_intent_id,
                },
            )
            raise BusinessLogicError(f"Refund error: {e}")

        # Update Payment record
        refunded_cents = refund.amount
        refunded_decimal = Decimal(refunded_cents) / 100
        payment.refund_id = refund.id
        payment.refunded_amount = (
            payment.refunded_amount or Decimal("0")
        ) + refunded_decimal
        payment.status = (
            Payment.STATUS_REFUNDED
            if payment.refunded_amount >= payment.amount
            else Payment.STATUS_PARTIALLY_REFUNDED
        )
        payment.save(
            update_fields=["refund_id", "refunded_amount", "status", "updated_at"]
        )

        # Flip order status if fully refunded
        if payment.status == Payment.STATUS_REFUNDED:
            Order.objects.filter(pk=payment.order_id).update(status="refunded")

        logger.info(
            f"Refund {refund.id} issued for intent {payment_intent_id}: "
            f"{refunded_decimal} {payment.currency}",
            extra={
                "event_type": "refund_created",
                "refund_id": refund.id,
                "payment_intent_id": payment_intent_id,
                "amount_cents": refunded_cents,
                "reason": reason,
            },
        )

        try:
            order = (
                Order.objects.filter(pk=payment.order_id).select_related("user").first()
            )
            if order:
                from notifications.services.notification_service import (
                    NotificationService,
                )

                NotificationService.create_notification(
                    user=order.user,
                    title="Refund Initiated",
                    message=f"A refund of ${refunded_decimal} has been initiated for order #{str(order.id)[:8].upper()}.",
                    notification_type="order",
                )
        except Exception as e:
            logger.warning(f"Could not send refund initiated notification: {e}")

        return {
            "refund_id": refund.id,
            "payment_intent_id": payment_intent_id,
            "amount": refunded_cents,
            "currency": payment.currency,
            "status": refund.status,
        }
