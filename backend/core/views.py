"""
Core API views for TechNova e-commerce platform.

This module provides API endpoints for health checks, metrics, and admin
audit log management.
"""

import uuid
from django.http import JsonResponse
from django.utils import timezone
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAdminUser
from rest_framework.views import APIView

from .models import AuditLog
from .serializers import AuditLogSerializer
from .services.audit_service import AuditService


# ==================== Error Handlers ====================


def _json_error_response(status_code, code, message, details=None):
    return JsonResponse(
        {
            "error": {
                "code": code,
                "message": message,
                "details": details or {},
                "timestamp": timezone.now().isoformat(),
                "request_id": str(uuid.uuid4()),
            }
        },
        status=status_code,
    )


def json_not_found(request, exception):
    return _json_error_response(404, "NOT_FOUND", "Endpoint not found")


def json_permission_denied(request, exception):
    return _json_error_response(403, "PERMISSION_DENIED", "Permission denied")


def json_server_error(request):
    return _json_error_response(500, "INTERNAL_ERROR", "An unexpected error occurred")


# ==================== Health Check Endpoints ====================

from .services.health_service import HealthCheckService


class HealthCheckView(APIView):
    """
    Health check endpoint for monitoring overall application health.

    GET /health/
    Returns overall health status with individual service checks.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        """Return overall health status."""
        health = HealthCheckService.get_overall_health()

        # Return 503 if unhealthy
        status_code = (
            status.HTTP_200_OK
            if health["status"] == "healthy"
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )

        return Response(health, status=status_code)


class ReadinessCheckView(APIView):
    """
    Readiness probe endpoint for Kubernetes deployments.

    GET /health/ready/
    Returns readiness status.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        """Return readiness status."""
        readiness = HealthCheckService.get_readiness()

        status_code = (
            status.HTTP_200_OK
            if readiness["ready"]
            else status.HTTP_503_SERVICE_UNAVAILABLE
        )

        return Response(readiness, status=status_code)


class LivenessCheckView(APIView):
    """
    Liveness probe endpoint for Kubernetes deployments.

    GET /health/live/
    Returns liveness status.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        """Return liveness status."""
        liveness = HealthCheckService.get_liveness()

        return Response(liveness, status=status.HTTP_200_OK)


class MetricsView(APIView):
    """
    Metrics endpoint for application monitoring.

    GET /metrics/
    Returns application metrics.
    """

    permission_classes = [AllowAny]

    def get(self, request):
        """Return application metrics."""
        metrics_data = HealthCheckService.get_metrics()

        return Response(metrics_data, status=status.HTTP_200_OK)


# ==================== Admin API Views - Audit Log ====================


class AuditLogListView(generics.ListAPIView):
    """
    Admin endpoint to list audit logs with filtering support.

    GET /api/v1/core/admin/audit-logs/
    GET /api/v1/core/admin/audit-logs/?user_id=<id>&event_type=<type>&success=true
    Requires admin authentication.
    """

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return audit logs filtered by query parameters."""
        params = dict(self.request.query_params)

        # Convert string params to appropriate types
        if "user_id" in params:
            params["user_id"] = int(params["user_id"][0])
        if "success" in params:
            params["success"] = params["success"][0].lower() == "true"

        limit = int(self.request.query_params.get("limit", 100))

        return AuditService.get_filtered_audit_logs(params, limit)


class AuditLogDetailView(generics.RetrieveAPIView):
    """
    Admin endpoint to retrieve a single audit log by ID.

    GET /api/v1/core/admin/audit-logs/<uuid>/
    Requires admin authentication.
    """

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAdminUser]
    lookup_field = "id"

    def get_queryset(self):
        return AuditLog.objects.all()


class AuditLogStatsView(generics.ListAPIView):
    """
    Admin endpoint to get audit log statistics.

    GET /api/v1/core/admin/audit-logs/stats/
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def list(self, request):
        """Return audit log statistics."""
        stats = AuditService.get_audit_log_stats()
        return Response(stats)


class AuditLogCleanupView(APIView):
    """
    Admin endpoint to clean up old audit logs.

    POST /api/v1/core/admin/audit-logs/cleanup/
    {
        "days": 90
    }
    Requires admin authentication.
    """

    permission_classes = [permissions.IsAdminUser]

    def post(self, request):
        """Delete audit logs older than specified days."""
        days = int(request.data.get("days", 90))
        deleted_count = AuditService.delete_old_audit_logs(days)
        return Response(
            {
                "deleted_count": deleted_count,
                "message": f"Successfully deleted {deleted_count} audit logs older than {days} days",
            }
        )


class FailedAuditLogsView(generics.ListAPIView):
    """
    Admin endpoint to list failed audit logs.

    GET /api/v1/core/admin/audit-logs/failed/
    Requires admin authentication.
    """

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return failed audit logs."""
        limit = int(self.request.query_params.get("limit", 100))
        return AuditService.get_failed_audit_logs(limit)


class UserAuditLogsView(generics.ListAPIView):
    """
    Admin endpoint to list audit logs for a specific user.

    GET /api/v1/core/admin/audit-logs/user/<user_id>/
    Requires admin authentication.
    """

    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAdminUser]

    def get_queryset(self):
        """Return audit logs for a specific user."""
        user_id = self.kwargs.get("user_id")
        limit = int(self.request.query_params.get("limit", 100))
        return AuditService.get_audit_logs_by_user(user_id, limit)
