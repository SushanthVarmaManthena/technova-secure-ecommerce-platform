from django.urls import path
from .views import (
    NotificationListView,
    UnreadCountView,
    MarkAsReadView,
    MarkAllReadView,
    NotificationCreateView,
)

urlpatterns = [
    path('', NotificationListView.as_view(), name='notification_list'),
    path('unread-count/', UnreadCountView.as_view(), name='notification_unread_count'),
    path('mark-all-read/', MarkAllReadView.as_view(), name='notification_mark_all_read'),
    path('<uuid:pk>/read/', MarkAsReadView.as_view(), name='notification_mark_read'),
    path('admin/create/', NotificationCreateView.as_view(), name='notification_create'),
]
