"""
Audit service for TechNova e-commerce platform.

This module provides business logic for managing audit logs including
creation, retrieval, filtering, and cleanup operations.
"""

import logging
from django.db.models import QuerySet
from django.utils import timezone
from datetime import timedelta
from core.exceptions import NotFoundError
from core.logging import log_service_call
from ..models import AuditLog

logger = logging.getLogger(__name__)


class AuditService:
    """
    Service for managing audit logs.

    Provides methods for creating, retrieving, filtering, and cleaning up
    audit log entries.
    """

    @staticmethod
    @log_service_call
    def create_audit_log(data: dict):
        """
        Create a new audit log entry.

        Args:
            data (dict): Audit log data including event_type, user, action,
                         resource, success, ip_address, user_agent, and details

        Returns:
            AuditLog: Created audit log instance
        """
        logger.debug(
            f"Creating audit log: {data.get('event_type')} - {data.get('action')}"
        )

        audit_log = AuditLog.objects.create(
            event_type=data["event_type"],
            user=data.get("user"),
            action=data["action"],
            resource=data.get("resource"),
            success=data["success"],
            ip_address=data["ip_address"],
            user_agent=data["user_agent"],
            details=data.get("details", {}),
        )

        logger.debug(f"Created audit log: {audit_log.id}")
        return audit_log

    @staticmethod
    @log_service_call
    def get_audit_log_by_id(log_id: str):
        """
        Get an audit log by its ID.

        Args:
            log_id (str): UUID of the audit log

        Returns:
            AuditLog: Audit log instance

        Raises:
            NotFoundError: If audit log not found
        """
        logger.debug(f"Getting audit log by ID: {log_id}")
        try:
            return AuditLog.objects.select_related("user").get(id=log_id)
        except AuditLog.DoesNotExist:
            raise NotFoundError(
                message="Audit log not found", details={"log_id": log_id}
            )

    @staticmethod
    @log_service_call
    def get_all_audit_logs(limit: int = 100) -> QuerySet:
        """
        Get all audit logs ordered by timestamp (newest first).

        Args:
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Audit log instances
        """
        logger.debug("Getting all audit logs")
        return AuditLog.objects.select_related("user").order_by("-timestamp")[:limit]

    @staticmethod
    @log_service_call
    def get_audit_logs_by_user(user_id: int, limit: int = 100) -> QuerySet:
        """
        Get audit logs for a specific user.

        Args:
            user_id (int): ID of the user
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Audit logs for the user
        """
        logger.debug(f"Getting audit logs for user: {user_id}")
        return (
            AuditLog.objects.filter(user_id=user_id)
            .select_related("user")
            .order_by("-timestamp")[:limit]
        )

    @staticmethod
    @log_service_call
    def get_audit_logs_by_event_type(event_type: str, limit: int = 100) -> QuerySet:
        """
        Get audit logs for a specific event type.

        Args:
            event_type (str): Type of event (auth, permission, data_access, etc.)
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Audit logs for the event type
        """
        logger.debug(f"Getting audit logs for event type: {event_type}")
        return (
            AuditLog.objects.filter(event_type=event_type)
            .select_related("user")
            .order_by("-timestamp")[:limit]
        )

    @staticmethod
    @log_service_call
    def get_failed_audit_logs(limit: int = 100) -> QuerySet:
        """
        Get failed audit logs (success=False).

        Args:
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Failed audit logs
        """
        logger.debug("Getting failed audit logs")
        return (
            AuditLog.objects.filter(success=False)
            .select_related("user")
            .order_by("-timestamp")[:limit]
        )

    @staticmethod
    @log_service_call
    def get_audit_logs_by_date_range(
        start_date, end_date, limit: int = 100
    ) -> QuerySet:
        """
        Get audit logs within a date range.

        Args:
            start_date: Start date/time
            end_date: End date/time
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Audit logs within the date range
        """
        logger.debug(f"Getting audit logs from {start_date} to {end_date}")
        return (
            AuditLog.objects.filter(timestamp__gte=start_date, timestamp__lte=end_date)
            .select_related("user")
            .order_by("-timestamp")[:limit]
        )

    @staticmethod
    @log_service_call
    def get_filtered_audit_logs(params: dict, limit: int = 100) -> QuerySet:
        """
        Get audit logs with filtering applied.

        Supports filtering by user_id, event_type, success, start_date, end_date,
        and ip_address. Results can be limited.

        Args:
            params (dict): Query parameters for filtering:
                - user_id (int): Filter by user ID
                - event_type (str): Filter by event type
                - success (bool): Filter by success status
                - start_date (datetime): Start date filter
                - end_date (datetime): End date filter
                - ip_address (str): Filter by IP address
                - action (str): Filter by action name (partial match)
            limit (int): Maximum number of logs to return

        Returns:
            QuerySet: Filtered audit logs
        """
        logger.debug(f"Getting filtered audit logs with params: {params}")

        queryset = AuditLog.objects.select_related("user")

        user_id = params.get("user_id")
        if user_id:
            queryset = queryset.filter(user_id=user_id)

        event_type = params.get("event_type")
        if event_type:
            queryset = queryset.filter(event_type=event_type)

        success = params.get("success")
        if success is not None:
            queryset = queryset.filter(success=success)

        start_date = params.get("start_date")
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)

        end_date = params.get("end_date")
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)

        ip_address = params.get("ip_address")
        if ip_address:
            queryset = queryset.filter(ip_address=ip_address)

        action = params.get("action")
        if action:
            queryset = queryset.filter(action__icontains=action)

        return queryset.order_by("-timestamp")[:limit]

    @staticmethod
    @log_service_call
    def delete_old_audit_logs(days: int = 90) -> int:
        """
        Delete audit logs older than specified days.

        Args:
            days (int): Number of days to keep (default 90)

        Returns:
            int: Number of deleted records
        """
        logger.info(f"Deleting audit logs older than {days} days")

        cutoff_date = timezone.now() - timedelta(days=days)
        deleted_count, _ = AuditLog.objects.filter(timestamp__lt=cutoff_date).delete()

        logger.info(f"Deleted {deleted_count} audit logs")
        return deleted_count

    @staticmethod
    @log_service_call
    def get_audit_log_stats() -> dict:
        """
        Get audit log statistics.

        Returns:
            dict: Statistics including total count, counts by event type,
                  success/failure counts, and recent activity
        """
        logger.debug("Getting audit log statistics")

        from django.db.models import Count

        # Total count
        total = AuditLog.objects.count()

        # Counts by event type
        by_event_type = dict(
            AuditLog.objects.values("event_type")
            .annotate(count=Count("id"))
            .values_list("event_type", "count")
        )

        # Success/failure counts
        success_count = AuditLog.objects.filter(success=True).count()
        failure_count = AuditLog.objects.filter(success=False).count()

        # Today's count
        today = timezone.now().date()
        today_count = AuditLog.objects.filter(timestamp__date=today).count()

        return {
            "total": total,
            "by_event_type": by_event_type,
            "success_count": success_count,
            "failure_count": failure_count,
            "today_count": today_count,
        }
