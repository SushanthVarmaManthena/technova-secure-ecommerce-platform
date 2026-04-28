"""
Order models for TechNova e-commerce platform.

This module defines the Order and OrderItem models for managing
customer orders, payments, and order history.
"""

import uuid
from django.db import models
from django.utils import timezone
from accounts.models import User
from catalog.models import Product
from django.core.validators import MinValueValidator, MaxValueValidator
from django.core.exceptions import ValidationError
from core.utils import get_absolute_url


class Order(models.Model):
    """
    Order model representing a customer purchase.

    Tracks order status, pricing, payment information, and shipping details.
    Supports multiple order statuses from pending to delivered/cancelled.

    Attributes:
        id (UUID): Unique order identifier
        user (ForeignKey): Customer who placed the order
        status (str): Current order status
        subtotal (Decimal): Sum of all order items before tax and shipping
        tax (Decimal): Tax amount
        shipping (Decimal): Shipping cost
        total (Decimal): Total order amount (subtotal + tax + shipping)
        payment_intent_id (str): Stripe payment intent ID
        payment_method (str): Payment method used
        paid_at (DateTime): Timestamp when payment was confirmed
        shipping_address (JSON): Shipping address details
        tracking_number (str): Shipment tracking number
        created_at (DateTime): Order creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    STATUS_CHOICES = [
        ("pending", "Pending"),
        ("paid", "Paid"),
        ("processing", "Processing"),
        ("shipped", "Shipped"),
        ("delivered", "Delivered"),
        ("cancelled", "Cancelled"),
        ("refunded", "Refunded"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name="orders",
        help_text="Customer who placed the order",
    )
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default="pending",
        help_text="Current order status",
    )

    # Pricing
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Sum of all order items before tax and shipping",
    )
    tax = models.DecimalField(max_digits=10, decimal_places=2, help_text="Tax amount")
    shipping = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Shipping cost"
    )
    total = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Total order amount (subtotal + tax + shipping)",
    )

    # Payment
    payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        null=True,
        blank=True,
        help_text="Stripe payment intent ID",
    )
    payment_method = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Payment method used (e.g., card, paypal)",
    )
    paid_at = models.DateTimeField(
        null=True, blank=True, help_text="Timestamp when payment was confirmed"
    )

    # Shipping
    shipping_address = models.JSONField(
        help_text="Shipping address details (street, city, state, zip, country)"
    )
    tracking_number = models.CharField(
        max_length=255, null=True, blank=True, help_text="Shipment tracking number"
    )

    # Audit
    created_at = models.DateTimeField(
        auto_now_add=True, help_text="Order creation timestamp"
    )
    updated_at = models.DateTimeField(auto_now=True, help_text="Last update timestamp")

    class Meta:
        indexes = [
            models.Index(fields=["user", "status"]),
            models.Index(fields=["payment_intent_id"]),
            models.Index(fields=["created_at"]),
            models.Index(fields=["status", "created_at"]),
        ]
        ordering = ["-created_at"]
        verbose_name = "Order"
        verbose_name_plural = "Orders"

    def __str__(self):
        """String representation of the order."""
        return f"Order {self.id} - {self.user.email} - {self.status}"

    def can_be_cancelled(self):
        """
        Check if order can be cancelled.

        Returns:
            bool: True if order can be cancelled
        """
        return self.status in ["pending", "paid", "processing"]

    def mark_as_paid(self):
        """Mark order as paid and set paid_at timestamp."""
        self.status = "paid"
        self.paid_at = timezone.now()
        self.save()

    def calculate_total(self):
        """
        Calculate and update order total.

        Returns:
            Decimal: Total order amount
        """
        self.total = self.subtotal + self.tax + self.shipping
        return self.total


class OrderItem(models.Model):
    """
    Order line item representing a product in an order.

    Stores a snapshot of product details at the time of purchase
    to preserve historical data even if the product is later modified.

    Attributes:
        id (UUID): Unique order item identifier
        order (ForeignKey): Parent order
        product (ForeignKey): Product being ordered
        quantity (int): Quantity ordered
        price (Decimal): Price per unit at time of order
        product_snapshot (JSON): Complete product details at time of order
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE, related_name="items", help_text="Parent order"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.PROTECT,
        help_text="Product being ordered (protected from deletion)",
    )
    quantity = models.IntegerField(help_text="Quantity ordered")
    price = models.DecimalField(
        max_digits=10, decimal_places=2, help_text="Price per unit at time of order"
    )

    # Snapshot product details at time of order
    product_snapshot = models.JSONField(
        help_text="Complete product details at time of order (title, description, image, etc.)"
    )

    class Meta:
        indexes = [
            models.Index(fields=["order"]),
            models.Index(fields=["product"]),
        ]
        verbose_name = "Order Item"
        verbose_name_plural = "Order Items"

    def __str__(self):
        """String representation of the order item."""
        return f"{self.product.title} x {self.quantity}"

    def get_subtotal(self):
        """
        Calculate subtotal for this order item.

        Returns:
            Decimal: Subtotal (price * quantity)
        """
        return self.price * self.quantity

    def create_product_snapshot(self):
        """
        Create a snapshot of product details.

        Returns:
            dict: Product snapshot with all relevant details
        """
        return {
            "id": str(self.product.id),
            "title": self.product.title,
            "slug": self.product.slug,
            "description": self.product.description,
            "short_description": self.product.short_description,
            "price": str(self.product.price),
            "discounted_price": (
                str(self.product.discounted_price)
                if self.product.discounted_price
                else None
            ),
            "image": (
                get_absolute_url(self.product.image.url) if self.product.image else None
            ),
            "category": (
                {
                    "id": str(self.product.category.id),
                    "name": self.product.category.name,
                    "slug": self.product.category.slug,
                }
                if self.product.category
                else None
            ),
        }


class Payment(models.Model):
    """
    Payment record linked to an Order.

    Persists every payment attempt and its outcome so the order history
    is fully auditable independent of Stripe's dashboard.

    Attributes:
        id (UUID): Unique payment identifier
        order (OneToOne): The order this payment belongs to
        payment_intent_id (str): Stripe PaymentIntent ID
        amount (Decimal): Charged amount in the order currency
        currency (str): ISO 4217 currency code (e.g. 'usd')
        status (str): Payment lifecycle status
        payment_method (str): Stripe payment method type (e.g. 'card')
        failure_message (str): Stripe failure message when status is 'failed'
        refund_id (str): Stripe Refund ID when a refund has been issued
        refunded_amount (Decimal): Amount refunded (0 if none)
        metadata (JSON): Raw Stripe metadata for debugging
        created_at (DateTime): Record creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    STATUS_PENDING = "pending"
    STATUS_SUCCEEDED = "succeeded"
    STATUS_FAILED = "failed"
    STATUS_CANCELLED = "cancelled"
    STATUS_REFUNDED = "refunded"
    STATUS_PARTIALLY_REFUNDED = "partially_refunded"

    STATUS_CHOICES = [
        (STATUS_PENDING, "Pending"),
        (STATUS_SUCCEEDED, "Succeeded"),
        (STATUS_FAILED, "Failed"),
        (STATUS_CANCELLED, "Cancelled"),
        (STATUS_REFUNDED, "Refunded"),
        (STATUS_PARTIALLY_REFUNDED, "Partially Refunded"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    order = models.OneToOneField(
        Order,
        on_delete=models.CASCADE,
        related_name="payment",
        help_text="The order this payment record belongs to",
    )
    payment_intent_id = models.CharField(
        max_length=255,
        unique=True,
        help_text="Stripe PaymentIntent ID",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        help_text="Charged amount",
    )
    currency = models.CharField(
        max_length=3,
        default="usd",
        help_text="ISO 4217 currency code",
    )
    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default=STATUS_PENDING,
    )
    payment_method = models.CharField(
        max_length=50,
        null=True,
        blank=True,
        help_text="Stripe payment method type (e.g. card)",
    )
    failure_message = models.TextField(
        null=True,
        blank=True,
        help_text="Stripe failure message when status is failed",
    )
    refund_id = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="Stripe Refund ID",
    )
    refunded_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        help_text="Amount refunded so far",
    )
    metadata = models.JSONField(
        default=dict,
        blank=True,
        help_text="Raw Stripe metadata for debugging",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["payment_intent_id"]),
            models.Index(fields=["status"]),
            models.Index(fields=["order"]),
        ]
        verbose_name = "Payment"
        verbose_name_plural = "Payments"

    def __str__(self):
        return f"Payment {self.payment_intent_id} – {self.status}"

    @property
    def is_refundable(self):
        """True when the payment can still be (partially) refunded."""
        return self.status in (self.STATUS_SUCCEEDED, self.STATUS_PARTIALLY_REFUNDED)


class Coupon(models.Model):
    """
    Coupon model for discount codes and promotions.

    Supports percentage and fixed amount discounts with usage limits
    and expiration dates.

    Attributes:
        id (UUID): Unique coupon identifier
        code (str): Coupon code (unique)
        name (str): Display name for the coupon
        discount_type (str): Type of discount (percentage or fixed)
        discount_value (Decimal): Discount amount or percentage
        max_redemptions (int): Maximum number of times this coupon can be used
        times_redeemed (int): Number of times this coupon has been used
        min_order_amount (Decimal): Minimum order amount to use this coupon
        expires_at (DateTime): Expiration date (optional)
        is_active (bool): Whether the coupon is active
        created_at (DateTime): Creation timestamp
        updated_at (DateTime): Last update timestamp
    """

    DISCOUNT_TYPE_CHOICES = [
        ("percentage", "Percentage"),
        ("fixed", "Fixed Amount"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    code = models.CharField(max_length=50, unique=True, help_text="Unique coupon code")
    name = models.CharField(max_length=255, help_text="Display name for the coupon")
    discount_type = models.CharField(
        max_length=20,
        choices=DISCOUNT_TYPE_CHOICES,
        default="percentage",
        help_text="Type of discount",
    )
    discount_value = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(0)],
        help_text="Discount amount or percentage",
    )
    max_redemptions = models.IntegerField(
        validators=[MinValueValidator(1)],
        help_text="Maximum number of times this coupon can be used",
    )
    times_redeemed = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Number of times this coupon has been used",
    )
    min_order_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=0,
        validators=[MinValueValidator(0)],
        help_text="Minimum order amount to use this coupon",
    )
    expires_at = models.DateTimeField(
        null=True, blank=True, help_text="Expiration date (optional)"
    )
    is_active = models.BooleanField(
        default=True, help_text="Whether the coupon is active"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["code"]),
            models.Index(fields=["is_active"]),
            models.Index(fields=["expires_at"]),
        ]
        constraints = [
            models.CheckConstraint(
                check=models.Q(discount_value__gte=0),
                name="coupon_discount_value_positive",
            ),
            models.CheckConstraint(
                check=models.Q(max_redemptions__gte=1),
                name="coupon_max_redemptions_positive",
            ),
            models.CheckConstraint(
                check=models.Q(times_redeemed__gte=0),
                name="coupon_times_redeemed_non_negative",
            ),
            models.CheckConstraint(
                check=models.Q(times_redeemed__lte=models.F("max_redemptions")),
                name="coupon_times_redeemed_within_limit",
            ),
        ]

    def __str__(self):
        """String representation of the coupon."""
        return f"{self.code} - {self.name}"

    def clean(self):
        """Validate coupon data."""
        if self.discount_type == "percentage" and self.discount_value > 100:
            raise ValidationError("Percentage discount cannot exceed 100%")

        if self.times_redeemed > self.max_redemptions:
            raise ValidationError("Times redeemed cannot exceed max redemptions")

    def is_valid(self):
        """
        Check if coupon is valid for use.

        Returns:
            bool: True if coupon can be used
        """
        if not self.is_active:
            return False

        if self.times_redeemed >= self.max_redemptions:
            return False

        if self.expires_at and timezone.now() > self.expires_at:
            return False

        return True

    def can_be_used_for_order(self, order_amount):
        """
        Check if coupon can be used for a specific order amount.

        Args:
            order_amount (Decimal): Order total amount

        Returns:
            bool: True if coupon can be applied to this order
        """
        if not self.is_valid():
            return False

        return order_amount >= self.min_order_amount

    def calculate_discount(self, order_amount):
        """
        Calculate discount amount for a given order total.

        Args:
            order_amount (Decimal): Order total amount

        Returns:
            Decimal: Discount amount
        """
        if not self.can_be_used_for_order(order_amount):
            return 0

        if self.discount_type == "percentage":
            return order_amount * (self.discount_value / 100)
        else:  # fixed
            return min(self.discount_value, order_amount)

    def redeem(self):
        """
        Mark coupon as redeemed (increment usage counter).

        Raises:
            ValidationError: If coupon cannot be redeemed
        """
        if not self.is_valid():
            raise ValidationError("Coupon is not valid for redemption")

        self.times_redeemed += 1
        self.save(update_fields=["times_redeemed"])
