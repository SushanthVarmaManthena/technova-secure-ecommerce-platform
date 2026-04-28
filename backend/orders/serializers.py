"""
Order serializers for TechNova e-commerce platform.

This module provides serializers for Order, OrderItem, and Coupon models
to validate and serialize order data for API responses.
"""

from rest_framework import serializers
from .models import Order, OrderItem, Coupon, Payment
from core.utils import get_absolute_url


class OrderItemSerializer(serializers.ModelSerializer):
    """Serializer for OrderItem model."""

    product_title = serializers.CharField(source="product.title", read_only=True)
    product_image = serializers.SerializerMethodField()
    product_slug = serializers.SerializerMethodField()
    has_review = serializers.SerializerMethodField()
    rating = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "product",
            "product_title",
            "product_slug",
            "product_image",
            "quantity",
            "price",
            "product_snapshot",
            "has_review",
            "rating",
        ]
        read_only_fields = ["id", "product_snapshot"]

    def get_product_image(self, obj):
        """Get product image URL from snapshot or product."""
        if obj.product_snapshot and obj.product_snapshot.get("image"):
            return obj.product_snapshot.get("image")
        if obj.product.image:
            return get_absolute_url(obj.product.image.url)
        return None

    def get_product_slug(self, obj):
        """Get product slug."""
        return obj.product.slug if obj.product else None

    def get_has_review(self, obj):
        """Check if user has already reviewed this product."""
        try:
            from catalog.models import Review

            user = self.context.get("user") if self.context else None
            if not user:
                return False
            return Review.objects.filter(
                product=obj.product, user=user, is_approved=True
            ).exists()
        except:
            return False

    def get_rating(self, obj):
        """Get user's rating if reviewed."""
        try:
            from catalog.models import Review

            user = self.context.get("user") if self.context else None
            if not user:
                return 0
            review = Review.objects.filter(
                product=obj.product, user=user, is_approved=True
            ).first()
            return review.ratings if review else 0
        except:
            return 0


class OrderSerializer(serializers.ModelSerializer):
    """Serializer for Order model."""

    items = OrderItemSerializer(many=True, read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)
    order_number = serializers.SerializerMethodField()

    class Meta:
        model = Order
        fields = [
            "id",
            "order_number",
            "user",
            "user_email",
            "status",
            "subtotal",
            "tax",
            "shipping",
            "total",
            "payment_intent_id",
            "payment_method",
            "paid_at",
            "shipping_address",
            "tracking_number",
            "items",
            "created_at",
            "updated_at",
        ]
        read_only_fields = [
            "id",
            "subtotal",
            "tax",
            "shipping",
            "total",
            "paid_at",
            "created_at",
            "updated_at",
        ]

    def get_order_number(self, obj):
        """Generate order number from ID."""
        return str(obj.id)[:8].upper()


class OrderCreateSerializer(serializers.Serializer):
    """Serializer for creating a new order."""

    items = serializers.ListField(
        child=serializers.DictField(child=serializers.CharField())
    )
    shipping_address = serializers.JSONField()
    payment_method = serializers.CharField(max_length=50)
    coupon_code = serializers.CharField(max_length=50, required=False, allow_blank=True)


class CouponSerializer(serializers.ModelSerializer):
    """Serializer for Coupon model."""

    class Meta:
        model = Coupon
        fields = [
            "id",
            "code",
            "name",
            "discount_type",
            "discount_value",
            "max_redemptions",
            "times_redeemed",
            "min_order_amount",
            "expires_at",
            "is_active",
            "created_at",
        ]
        read_only_fields = ["id", "times_redeemed", "created_at"]


class CouponValidateSerializer(serializers.Serializer):
    """Serializer for validating a coupon code."""

    code = serializers.CharField(max_length=50)
    order_amount = serializers.DecimalField(max_digits=10, decimal_places=2)


class PaymentSerializer(serializers.ModelSerializer):
    """Read-only serializer for the Payment model."""

    order_id = serializers.UUIDField(source="order.id", read_only=True)

    class Meta:
        model = Payment
        fields = [
            "id",
            "order_id",
            "payment_intent_id",
            "amount",
            "currency",
            "status",
            "payment_method",
            "failure_message",
            "refund_id",
            "refunded_amount",
            "metadata",
            "created_at",
            "updated_at",
        ]
        read_only_fields = fields


class CreatePaymentIntentSerializer(serializers.Serializer):
    """Input serializer for creating a Stripe PaymentIntent."""

    order_id = serializers.UUIDField()


class ConfirmPaymentSerializer(serializers.Serializer):
    """Input serializer for client-side payment confirmation."""

    payment_intent_id = serializers.CharField(max_length=255)
    payment_method = serializers.CharField(max_length=50, default="card")


class RefundSerializer(serializers.Serializer):
    """Input serializer for issuing a refund."""

    payment_intent_id = serializers.CharField(max_length=255)
    amount = serializers.IntegerField(
        required=False,
        help_text="Amount in cents. Omit for full refund.",
    )
    reason = serializers.ChoiceField(
        choices=["duplicate", "fraudulent", "requested_by_customer"],
        required=False,
    )
