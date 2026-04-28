"""Admin configuration for Order models."""

from django.contrib import admin
from django.utils.html import format_html
from .models import Order, OrderItem, Payment, Coupon


class OrderItemInline(admin.TabularInline):
    """Inline admin for order items."""

    model = OrderItem
    extra = 0
    readonly_fields = ("product", "quantity", "price", "product_snapshot")
    can_delete = False


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """Admin configuration for Order model."""

    list_display = (
        "id",
        "user",
        "status",
        "total",
        "payment_method",
        "created_at",
        "paid_at",
    )
    list_filter = ("status", "payment_method", "created_at", "paid_at")
    search_fields = ("id", "user__email", "payment_intent_id", "tracking_number")
    readonly_fields = ("id", "created_at", "updated_at", "paid_at")
    inlines = [OrderItemInline]
    actions = ["mark_processing", "mark_shipped", "mark_delivered", "mark_cancelled"]

    fieldsets = (
        (
            "Order Information",
            {"fields": ("id", "user", "status", "created_at", "updated_at")},
        ),
        ("Pricing", {"fields": ("subtotal", "tax", "shipping", "total")}),
        ("Payment", {"fields": ("payment_intent_id", "payment_method", "paid_at")}),
        ("Shipping", {"fields": ("shipping_address", "tracking_number")}),
    )

    def mark_processing(self, request, queryset):
        queryset.update(status="processing")

    mark_processing.short_description = "Mark selected orders as Processing"

    def mark_shipped(self, request, queryset):
        queryset.update(status="shipped")

    mark_shipped.short_description = "Mark selected orders as Shipped"

    def mark_delivered(self, request, queryset):
        queryset.update(status="delivered")

    mark_delivered.short_description = "Mark selected orders as Delivered"

    def mark_cancelled(self, request, queryset):
        queryset.update(status="cancelled")

    mark_cancelled.short_description = "Mark selected orders as Cancelled"


@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    """Admin configuration for OrderItem model."""

    list_display = ("id", "order", "product", "quantity", "price")
    list_filter = ("order__status", "order__created_at")
    search_fields = ("order__id", "product__title")
    readonly_fields = ("id", "product_snapshot")
    raw_id_fields = ("order", "product")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    """Admin configuration for Payment model."""

    list_display = (
        "payment_intent_id",
        "order",
        "amount",
        "currency",
        "status",
        "payment_method",
        "refunded_amount",
        "created_at",
    )
    list_filter = ("status", "currency", "payment_method", "created_at")
    search_fields = ("payment_intent_id", "order__id", "refund_id")
    readonly_fields = ("id", "created_at", "updated_at")
    raw_id_fields = ("order",)

    fieldsets = (
        (
            "Payment Info",
            {"fields": ("id", "order", "payment_intent_id", "payment_method")},
        ),
        ("Amounts", {"fields": ("amount", "currency", "refunded_amount")}),
        ("Status", {"fields": ("status", "failure_message", "refund_id")}),
        (
            "Metadata",
            {
                "fields": ("metadata", "created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )


@admin.register(Coupon)
class CouponAdmin(admin.ModelAdmin):
    """Admin configuration for Coupon model."""

    list_display = (
        "code",
        "name",
        "discount_type",
        "discount_value",
        "times_redeemed",
        "max_redemptions",
        "min_order_amount",
        "expires_at",
        "is_active",
    )
    list_filter = ("discount_type", "is_active", "expires_at")
    search_fields = ("code", "name")
    readonly_fields = ("id", "times_redeemed", "created_at", "updated_at")
    actions = ["activate_coupons", "deactivate_coupons"]

    fieldsets = (
        ("Coupon Details", {"fields": ("id", "code", "name", "is_active")}),
        (
            "Discount",
            {"fields": ("discount_type", "discount_value", "min_order_amount")},
        ),
        (
            "Usage Limits",
            {"fields": ("max_redemptions", "times_redeemed", "expires_at")},
        ),
        (
            "Timestamps",
            {
                "fields": ("created_at", "updated_at"),
                "classes": ("collapse",),
            },
        ),
    )

    def activate_coupons(self, request, queryset):
        queryset.update(is_active=True)

    activate_coupons.short_description = "Activate selected coupons"

    def deactivate_coupons(self, request, queryset):
        queryset.update(is_active=False)

    deactivate_coupons.short_description = "Deactivate selected coupons"
