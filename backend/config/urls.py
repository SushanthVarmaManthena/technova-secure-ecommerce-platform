"""
URL configuration for TechNova backend.
"""

from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from core import views as core_views

urlpatterns = [
    # Health check and monitoring (unversioned)
    path('health/', core_views.HealthCheckView.as_view(), name='health_check'),
    path('health/ready/', core_views.ReadinessCheckView.as_view(), name='readiness_check'),
    path('health/live/', core_views.LivenessCheckView.as_view(), name='liveness_check'),
    path('metrics/', core_views.MetricsView.as_view(), name='metrics'),

    # API v1
    path('api/v1/auth/', include('accounts.auth_urls')),
    path('api/v1/accounts/', include('accounts.urls')),
    path('api/v1/catalog/', include('catalog.urls')),
    path('api/v1/content/', include('content.urls')),
    path('api/v1/settings/', include('settings.urls')),
    path('api/v1/cart-wishlist/', include('cart_wishlist.urls')),
    path('api/v1/blog/', include('blog.urls')),
    path('api/v1/media/', include('media_library.urls')),
    path('api/v1/notifications/', include('notifications.urls')),
    path('api/v1/mailing/', include('mailing.urls')),
    path('api/v1/orders/', include('orders.urls')),
    path('api/v1/core/', include('core.urls')),
]

handler404 = core_views.json_not_found
handler403 = core_views.json_permission_denied
handler500 = core_views.json_server_error

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)
