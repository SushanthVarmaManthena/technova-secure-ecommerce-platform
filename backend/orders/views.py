"""
Order API views for TechNova e-commerce platform.

This module provides API endpoints for managing orders, order items,
coupons, and Stripe payment processing.
"""

import logging
import stripe
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from decimal import Decimal

from .models import Order, Coupon, Payment
from .serializers import (
    OrderSerializer,
    OrderItemSerializer,
    CouponSerializer,
    CouponValidateSerializer,
    OrderCreateSerializer,
    PaymentSerializer,
    CreatePaymentIntentSerializer,
    ConfirmPaymentSerializer,
    RefundSerializer,
)
from .services import OrderService, CouponService, PaymentService

logger = logging.getLogger(__name__)


class StandardPagination(PageNumberPagination):
    """Standard pagination class with configurable page size."""

    page_size = 10
    page_size_query_param = "page_size"
    max_page_size = 100


# ==================== Customer Order Views ====================


class OrderListView(generics.ListAPIView):
    """
    List all orders for the authenticated user.

    GET /api/v1/orders/
    Requires authentication.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return orders for the current user."""
        return OrderService.get_user_orders(self.request.user)


class OrderDetailView(generics.RetrieveAPIView):
    """
    Retrieve a single order for the authenticated user.

    GET /api/v1/orders/<uuid>/
    Requires authentication.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        """Get order by ID for the current user."""
        order_id = self.kwargs.get("pk")
        return OrderService.get_order_by_id(order_id, self.request.user)

    def get_serializer_context(self):
        """Add user to serializer context."""
        context = super().get_serializer_context()
        context["user"] = self.request.user
        return context


class OrderCreateView(generics.CreateAPIView):
    """
    Create a new order.

    POST /api/v1/orders/create/
    {
        "items": [
            {"product_id": "<uuid>", "quantity": 1, "price": 99.99}
        ],
        "shipping_address": {
            "street": "123 Main St",
            "city": "New York",
            "state": "NY",
            "zip": "10001",
            "country": "US"
        },
        "payment_method": "card",
        "coupon_code": "SAVE10"
    }
    Requires authentication.
    """

    serializer_class = OrderCreateSerializer
    permission_classes = [permissions.IsAuthenticated]

    def create(self, request, *args, **kwargs):
        """Create a new order."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            order = OrderService.create_order(
                user=request.user,
                items=serializer.validated_data["items"],
                shipping_address=serializer.validated_data["shipping_address"],
                payment_method=serializer.validated_data["payment_method"],
                coupon_code=serializer.validated_data.get("coupon_code"),
            )

            output_serializer = OrderSerializer(order)
            logger.info(f"Order created: {order.id} for user {request.user.email}")

            return Response(output_serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f"Order creation error: {str(e)}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class OrderCancelView(APIView):
    """
    Cancel an order.

    POST /api/v1/orders/<uuid>/cancel/
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, pk):
        """Cancel an order."""
        order = OrderService.get_order_by_id(pk, request.user)

        if not order:
            return Response(
                {"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND
            )

        if not order.can_be_cancelled():
            return Response(
                {"error": "Order cannot be cancelled"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        updated_order = OrderService.cancel_order(pk, request.user)
        output_serializer = OrderSerializer(updated_order)

        return Response(output_serializer.data)


class ValidateCouponView(APIView):
    """
    Validate a coupon code.

    POST /api/v1/orders/coupons/validate/
    {
        "code": "SAVE10",
        "order_amount": 100.00
    }
    """

    permission_classes = [permissions.AllowAny]

    def post(self, request):
        """Validate coupon code."""
        serializer = CouponValidateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        result = CouponService.validate_coupon(
            code=serializer.validated_data["code"],
            order_amount=Decimal(str(serializer.validated_data["order_amount"])),
        )

        return Response(result)


# ==================== Admin Order Views ====================


class OrderListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all orders.

    GET /api/v1/orders/admin/orders/
    Requires admin authentication.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return all orders with optional filtering."""
        return Order.objects.select_related("user").prefetch_related("items").all()


class OrderDetailAdminView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a single order.

    GET /api/v1/orders/admin/orders/<uuid>/
    Requires admin authentication.
    """

    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "pk"

    def get_queryset(self):
        return Order.objects.select_related("user").prefetch_related("items").all()


class OrderStatusUpdateView(APIView):
    """
    Admin endpoint to update order status.

    PATCH /api/v1/orders/admin/orders/<uuid>/status/
    {
        "status": "shipped"
    }
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        """Update order status."""
        new_status = request.data.get("status")

        if not new_status:
            return Response(
                {"error": "Status is required"}, status=status.HTTP_400_BAD_REQUEST
            )

        order = OrderService.update_order_status(pk, new_status)

        if not order:
            return Response(
                {"error": "Order not found or invalid status"},
                status=status.HTTP_404_NOT_FOUND,
            )

        output_serializer = OrderSerializer(order)
        return Response(output_serializer.data)


class OrderTrackingUpdateView(APIView):
    """
    Admin endpoint to add tracking number.

    PATCH /api/v1/orders/admin/orders/<uuid>/tracking/
    {
        "tracking_number": "1Z999AA10123456784"
    }
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def patch(self, request, pk):
        """Add tracking number to order."""
        tracking_number = request.data.get("tracking_number")

        if not tracking_number:
            return Response(
                {"error": "Tracking number is required"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        order = OrderService.add_tracking_number(pk, tracking_number)

        if not order:
            return Response(
                {"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND
            )

        output_serializer = OrderSerializer(order)
        return Response(output_serializer.data)


class OrderStatsView(APIView):
    """
    Admin endpoint to get order statistics.

    GET /api/v1/orders/admin/stats/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def get(self, request):
        """Get order statistics."""
        stats = OrderService.get_order_stats()
        return Response(stats)


# ==================== Admin Coupon Views ====================


class CouponListCreateView(generics.ListCreateAPIView):
    """
    Admin endpoint to list and create coupons.

    GET /api/v1/orders/admin/coupons/
    POST /api/v1/orders/admin/coupons/
    Requires admin authentication.
    """

    serializer_class = CouponSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        """Return all coupons."""
        return Coupon.objects.all()

    def create(self, request, *args, **kwargs):
        """Create a new coupon."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        coupon = CouponService.create_coupon(serializer.validated_data)
        output = self.get_serializer(coupon)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class CouponDetailView(generics.RetrieveUpdateDestroyAPIView):
    """
    Admin endpoint to retrieve, update, or delete a coupon.

    GET /api/v1/orders/admin/coupons/<uuid>/
    PUT /api/v1/orders/admin/coupons/<uuid>/
    DELETE /api/v1/orders/admin/coupons/<uuid>/
    Requires admin authentication.
    """

    serializer_class = CouponSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "pk"

    def get_queryset(self):
        return Coupon.objects.all()

    def destroy(self, request, *args, **kwargs):
        """Delete a coupon."""
        instance = self.get_object()
        CouponService.delete_coupon(str(instance.id))
        return Response(status=status.HTTP_204_NO_CONTENT)


class CouponToggleView(APIView):
    """
    Admin endpoint to toggle coupon active status.

    POST /api/v1/orders/admin/coupons/<uuid>/toggle/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request, pk):
        """Toggle coupon status."""
        coupon = CouponService.toggle_coupon_status(pk)

        if not coupon:
            return Response(
                {"error": "Coupon not found"}, status=status.HTTP_404_NOT_FOUND
            )

        output_serializer = CouponSerializer(coupon)
        return Response(output_serializer.data)


# ==================== Payment Views ====================


class CreatePaymentIntentView(APIView):
    """
    Create a Stripe PaymentIntent for a pending order.

    POST /api/v1/orders/payments/create-intent/
    { "order_id": "<uuid>" }

    Returns the client_secret needed by Stripe.js on the frontend.
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = CreatePaymentIntentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        order = OrderService.get_order_by_id(
            str(serializer.validated_data["order_id"]),
            user=request.user,
        )
        if not order:
            return Response(
                {"error": "Order not found"},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            result = PaymentService.create_payment_intent(
                order=order,
                idempotency_key=f"order_{order.id}",
            )
            return Response(result, status=status.HTTP_201_CREATED)
        except Exception as e:
            logger.error(f"create_payment_intent error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class ConfirmPaymentView(APIView):
    """
    Confirm a payment after Stripe.js completes on the client.

    POST /api/v1/orders/payments/confirm/
    { "payment_intent_id": "pi_xxx", "payment_method": "card" }

    Marks the order as paid and persists the Payment record.
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = ConfirmPaymentSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        payment_intent_id = serializer.validated_data["payment_intent_id"]
        payment_method = serializer.validated_data.get("payment_method", "card")

        # Verify with Stripe before trusting the client
        try:
            PaymentService.confirm_payment(payment_intent_id)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        # Find the order via the payment intent
        order = Order.objects.filter(payment_intent_id=payment_intent_id).first()
        if not order:
            return Response(
                {"error": "Order not found"}, status=status.HTTP_404_NOT_FOUND
            )

        if order.user != request.user:
            return Response({"error": "Forbidden"}, status=status.HTTP_403_FORBIDDEN)

        updated_order = OrderService.confirm_payment(
            order_id=order.id,
            payment_intent_id=payment_intent_id,
            payment_method=payment_method,
        )

        return Response(OrderSerializer(updated_order).data)


class PaymentDetailView(generics.RetrieveAPIView):
    """
    Retrieve the Payment record for a specific order.

    GET /api/v1/orders/<uuid>/payment/
    Requires authentication (owner or admin).
    """

    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        order_id = self.kwargs["pk"]
        order = OrderService.get_order_by_id(order_id, user=self.request.user)
        if not order:
            from rest_framework.exceptions import NotFound

            raise NotFound("Order not found")
        try:
            return order.payment
        except Payment.DoesNotExist:
            from rest_framework.exceptions import NotFound

            raise NotFound("No payment record for this order yet")


@method_decorator(csrf_exempt, name="dispatch")
class StripeWebhookView(APIView):
    """
    Stripe webhook receiver.

    POST /api/v1/orders/payments/webhook/
    No authentication — verified via Stripe-Signature header.
    """

    permission_classes = [permissions.AllowAny]
    authentication_classes = []  # skip JWT for raw-body signature check

    def post(self, request):
        payload = request.body
        sig_header = request.META.get("HTTP_STRIPE_SIGNATURE", "")
        webhook_secret = getattr(settings, "STRIPE_WEBHOOK_SECRET", "")

        if not webhook_secret:
            logger.warning("STRIPE_WEBHOOK_SECRET not configured")
            return Response(
                {"error": "Webhook not configured"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        try:
            event = stripe.Webhook.construct_event(payload, sig_header, webhook_secret)
        except stripe.error.SignatureVerificationError as e:
            logger.warning(f"Webhook signature verification failed: {e}")
            return Response(
                {"error": "Invalid signature"}, status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        result = PaymentService.handle_webhook_event(
            event_type=event["type"],
            event_data=event["data"]["object"],
        )
        return Response(result)


# ==================== Admin Payment Views ====================


class PaymentListAdminView(generics.ListAPIView):
    """
    Admin endpoint to list all payment records.

    GET /api/v1/orders/admin/payments/
    Requires admin authentication.
    """

    serializer_class = PaymentSerializer
    permission_classes = [permissions.IsAdminUser]
    pagination_class = StandardPagination

    def get_queryset(self):
        qs = Payment.objects.select_related("order", "order__user").order_by(
            "-created_at"
        )
        status_filter = self.request.query_params.get("status")
        if status_filter:
            qs = qs.filter(status=status_filter)
        return qs


class RefundView(APIView):
    """
    Admin endpoint to issue a (partial) refund via Stripe.

    POST /api/v1/orders/admin/payments/refund/
    {
        "payment_intent_id": "pi_xxx",
        "amount": 5000,   // cents, optional – omit for full refund
        "reason": "requested_by_customer"
    }
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        serializer = RefundSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            result = PaymentService.refund_payment(
                payment_intent_id=serializer.validated_data["payment_intent_id"],
                amount=serializer.validated_data.get("amount"),
                reason=serializer.validated_data.get("reason"),
            )
            return Response(result)
        except Exception as e:
            logger.error(f"Refund error: {e}")
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
