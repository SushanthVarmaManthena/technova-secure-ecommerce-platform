"""
Notification API views for TechNova e-commerce platform.
"""

from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.pagination import PageNumberPagination
from django.shortcuts import get_object_or_404

from .models import Notification
from .serializers import NotificationSerializer
from .services import NotificationService


class NotificationPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100


class NotificationListView(generics.ListAPIView):
    """
    GET /api/v1/notifications/
    Returns paginated list of the authenticated user's notifications, newest first.
    """

    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAuthenticated]
    pagination_class = NotificationPagination

    def get_queryset(self):
        # Notification center is for in-app/websocket notifications only.
        # Email/SMS rows are delivery audit records and should not be listed in UI.
        return Notification.objects.filter(
            user=self.request.user,
            channel="websocket",
        ).order_by("-created_at")


class UnreadCountView(APIView):
    """
    GET /api/v1/notifications/unread-count/
    Returns the count of unread notifications for the authenticated user.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        count = NotificationService.get_unread_count(request.user)
        return Response({"count": count})


class MarkAsReadView(APIView):
    """
    PATCH /api/v1/notifications/{pk}/read/
    Marks a single notification as read. Returns 403 if the notification
    does not belong to the requesting user.
    """

    permission_classes = [permissions.IsAuthenticated]

    def patch(self, request, pk):
        notification = get_object_or_404(Notification, pk=pk)
        if notification.user != request.user:
            return Response(
                {"detail": "You do not have permission to modify this notification."},
                status=status.HTTP_403_FORBIDDEN,
            )
        notification = NotificationService.mark_as_read(pk)
        serializer = NotificationSerializer(notification)
        return Response(serializer.data)


class MarkAllReadView(APIView):
    """
    POST /api/v1/notifications/mark-all-read/
    Marks all notifications as read for the authenticated user.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        NotificationService.mark_all_as_read(request.user)
        return Response({"detail": "All notifications marked as read."})


class NotificationCreateView(generics.CreateAPIView):
    """
    POST /api/v1/notifications/admin/create/
    Admin endpoint to create a new notification for a user.
    """

    serializer_class = NotificationSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        notification = NotificationService.create_notification(
            data["user"],
            data["title"],
            data["message"],
        )
        output = self.get_serializer(notification)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)
