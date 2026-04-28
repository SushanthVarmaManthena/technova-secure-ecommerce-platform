"""
URL configuration for orders app.

This module defines URL patterns for order-related endpoints.
"""

from django.urls import path
from .views import (
    # Customer views
    OrderListView,
    OrderDetailView,
    OrderCreateView,
    OrderCancelView,
    ValidateCouponView,
    # Payment views
    CreatePaymentIntentView,
    ConfirmPaymentView,
    PaymentDetailView,
    StripeWebhookView,
    # Admin views
    OrderListAdminView,
    OrderDetailAdminView,
    OrderStatusUpdateView,
    OrderTrackingUpdateView,
    OrderStatsView,
    CouponListCreateView,
    CouponDetailView,
    CouponToggleView,
    PaymentListAdminView,
    RefundView,
)

urlpatterns = [
    # Customer – orders
    path('', OrderListView.as_view(), name='order_list'),
    path('create/', OrderCreateView.as_view(), name='order_create'),
    path('<uuid:pk>/', OrderDetailView.as_view(), name='order_detail'),
    path('<uuid:pk>/cancel/', OrderCancelView.as_view(), name='order_cancel'),
    path('<uuid:pk>/payment/', PaymentDetailView.as_view(), name='order_payment_detail'),

    # Customer – coupons
    path('coupons/validate/', ValidateCouponView.as_view(), name='coupon_validate'),

    # Payment – Stripe flow
    path('payments/create-intent/', CreatePaymentIntentView.as_view(), name='payment_create_intent'),
    path('payments/confirm/', ConfirmPaymentView.as_view(), name='payment_confirm'),
    path('payments/webhook/', StripeWebhookView.as_view(), name='stripe_webhook'),

    # Admin – orders
    path('admin/orders/', OrderListAdminView.as_view(), name='order_list_admin'),
    path('admin/orders/<uuid:pk>/', OrderDetailAdminView.as_view(), name='order_detail_admin'),
    path('admin/orders/<uuid:pk>/status/', OrderStatusUpdateView.as_view(), name='order_status_update'),
    path('admin/orders/<uuid:pk>/tracking/', OrderTrackingUpdateView.as_view(), name='order_tracking_update'),
    path('admin/stats/', OrderStatsView.as_view(), name='order_stats'),

    # Admin – coupons
    path('admin/coupons/', CouponListCreateView.as_view(), name='coupon_list_create'),
    path('admin/coupons/<uuid:pk>/', CouponDetailView.as_view(), name='coupon_detail'),
    path('admin/coupons/<uuid:pk>/toggle/', CouponToggleView.as_view(), name='coupon_toggle'),

    # Admin – payments
    path('admin/payments/', PaymentListAdminView.as_view(), name='payment_list_admin'),
    path('admin/payments/refund/', RefundView.as_view(), name='payment_refund'),
]
