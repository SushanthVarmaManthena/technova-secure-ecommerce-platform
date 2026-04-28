"""
Core API URL configuration for TechNova e-commerce platform.

This module provides URL routing for core admin endpoints including
audit log management.
"""

from django.urls import path
from .views import (
    AuditLogListView,
    AuditLogDetailView,
    AuditLogStatsView,
    AuditLogCleanupView,
    FailedAuditLogsView,
    UserAuditLogsView,
)

urlpatterns = [
    # Admin endpoints - Audit Logs
    path('admin/audit-logs/', AuditLogListView.as_view(), name='audit_log_list'),
    path('admin/audit-logs/stats/', AuditLogStatsView.as_view(), name='audit_log_stats'),
    path('admin/audit-logs/cleanup/', AuditLogCleanupView.as_view(), name='audit_log_cleanup'),
    path('admin/audit-logs/failed/', FailedAuditLogsView.as_view(), name='audit_log_failed'),
    path('admin/audit-logs/<uuid:id>/', AuditLogDetailView.as_view(), name='audit_log_detail'),
    path('admin/audit-logs/user/<int:user_id>/', UserAuditLogsView.as_view(), name='audit_log_user'),
]
