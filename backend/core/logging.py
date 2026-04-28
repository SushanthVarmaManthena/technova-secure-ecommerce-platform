"""
Structured logging utilities for TechNova backend.

This module provides decorators and utilities for consistent logging
across the application, including service method logging and audit logging.
"""

import logging
import socket
import time
from functools import wraps
from typing import Any, Callable, Optional
from core.exceptions import APIException

logger = logging.getLogger(__name__)


def get_host_ip_address(default: str = "127.0.0.1") -> str:
    """
    Resolve a non-loopback host IP address for internal audit logs.

    Falls back to 127.0.0.1 when resolution fails.
    """
    try:
        host = socket.gethostname()
        ip = socket.gethostbyname(host)
        if ip and ip != "127.0.0.1":
            return ip

        # Fallback strategy for environments where hostname resolves to loopback.
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
            sock.connect(("8.8.8.8", 80))
            resolved = sock.getsockname()[0]
            if resolved:
                return resolved
    except Exception:
        pass
    return default


class LevelRangeFilter(logging.Filter):
    """
    Filter log records by inclusive level range.
    """

    def __init__(self, min_level=None, max_level=None):
        super().__init__()
        self.min_level = self._resolve_level(min_level)
        self.max_level = self._resolve_level(max_level)

    @staticmethod
    def _resolve_level(level):
        if level is None:
            return None
        if isinstance(level, str):
            return logging._nameToLevel.get(level.upper(), logging.INFO)
        return level

    def filter(self, record):
        if self.min_level is not None and record.levelno < self.min_level:
            return False
        if self.max_level is not None and record.levelno > self.max_level:
            return False
        return True


def log_service_call(func: Callable) -> Callable:
    """
    Decorator to log service method calls with timing.

    This decorator automatically logs:
    - Method entry with parameters at DEBUG level
    - Method completion with duration at INFO level
    - Method failure with error details at ERROR level

    Args:
        func: The service method to wrap

    Returns:
        Wrapped function with logging

    Example:
        >>> class UserService:
        ...     @log_service_call
        ...     def create_user(self, email, password):
        ...         # Implementation
        ...         pass
    """

    @wraps(func)
    def wrapper(*args, **kwargs):
        start_time = time.time()

        # Get function name and class name if it's a method
        func_name = func.__name__
        class_name = None
        if args and hasattr(args[0].__class__, func_name):
            class_name = args[0].__class__.__name__

        full_name = f"{class_name}.{func_name}" if class_name else func_name

        # Log entry
        logger.debug(
            f"Service call started: {full_name}",
            extra={
                "function": func_name,
                "class": class_name,
                "call_args": str(args[1:]) if class_name else str(args),  # Skip self
                "call_kwargs": str(kwargs),
            },
        )

        try:
            result = func(*args, **kwargs)
            duration = time.time() - start_time

            # Log successful completion
            logger.info(
                f"Service call completed: {full_name}",
                extra={
                    "function": func_name,
                    "class": class_name,
                    "duration_ms": duration * 1000,
                    "success": True,
                },
            )
            return result

        except Exception as e:
            duration = time.time() - start_time

            # Log failure - don't include traceback for API exceptions (4xx errors)
            if isinstance(e, APIException):
                logger.warning(
                    f"Service call failed: {full_name}",
                    extra={
                        "function": func_name,
                        "class": class_name,
                        "duration_ms": duration * 1000,
                        "error": str(e),
                        "error_type": type(e).__name__,
                        "success": False,
                    },
                )
            else:
                logger.error(
                    f"Service call failed: {full_name}",
                    extra={
                        "function": func_name,
                        "class": class_name,
                        "duration_ms": duration * 1000,
                        "error": str(e),
                        "error_type": type(e).__name__,
                        "success": False,
                    },
                    exc_info=True,
                )
            raise

    return wrapper


class AuditLogger:
    """
    Structured audit logging for security-sensitive operations.

    This class provides static methods for logging various types of
    security events including authentication, authorization, and
    data access operations. Logs are written to both the logging system
    and the database for compliance and auditing.
    """

    @staticmethod
    def log_auth_event(
        user: Optional[Any],
        event_type: str,
        success: bool,
        ip_address: str,
        user_agent: str = "",
        details: Optional[dict] = None,
    ) -> None:
        """
        Log authentication events to both logging system and database.

        Args:
            user: User instance (can be None for failed login attempts)
            event_type: Type of auth event (e.g., 'login', 'logout', 'password_reset')
            success: Whether the operation succeeded
            ip_address: IP address of the request
            user_agent: User agent string
            details: Additional event details

        Example:
            >>> AuditLogger.log_auth_event(
            ...     user=user,
            ...     event_type="login",
            ...     success=True,
            ...     ip_address="192.168.1.1",
            ...     user_agent="Mozilla/5.0..."
            ... )
        """
        # Log to logging system
        logger.info(
            f"Auth event: {event_type}",
            extra={
                "event_type": "authentication",
                "auth_event": event_type,
                "user_id": str(user.id) if user else None,
                "user_email": user.email if user and hasattr(user, "email") else None,
                "success": success,
                "ip_address": ip_address,
                "details": details or {},
            },
        )

        # Log to database
        try:
            from core.models import AuditLog

            AuditLog.objects.create(
                event_type="auth",
                user=user,
                action=event_type,
                success=success,
                ip_address=ip_address,
                user_agent=user_agent,
                details=details or {},
            )
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {e}")

    @staticmethod
    def log_permission_check(
        user: Any,
        resource: str,
        action: str,
        granted: bool,
        ip_address: str = "",
        user_agent: str = "",
        reason: Optional[str] = None,
    ) -> None:
        """
        Log permission checks to both logging system and database.

        Args:
            user: User instance
            resource: Resource being accessed (e.g., 'order', 'product')
            action: Action being performed (e.g., 'read', 'write', 'delete')
            granted: Whether permission was granted
            ip_address: IP address of the request
            user_agent: User agent string
            reason: Optional reason for denial

        Example:
            >>> AuditLogger.log_permission_check(
            ...     user=user,
            ...     resource="order",
            ...     action="delete",
            ...     granted=False,
            ...     ip_address="192.168.1.1",
            ...     user_agent="Mozilla/5.0...",
            ...     reason="insufficient_permissions"
            ... )
        """
        # Log to logging system
        logger.info(
            f"Permission check: {action} on {resource}",
            extra={
                "event_type": "authorization",
                "user_id": str(user.id),
                "user_email": user.email if hasattr(user, "email") else None,
                "resource": resource,
                "action": action,
                "granted": granted,
                "reason": reason,
            },
        )

        # Log to database
        try:
            from core.models import AuditLog

            AuditLog.objects.create(
                event_type="permission",
                user=user,
                action=action,
                resource=resource,
                success=granted,
                ip_address=ip_address or "unknown",
                user_agent=user_agent,
                details={"reason": reason} if reason else {},
            )
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {e}")

    @staticmethod
    def log_data_access(
        user: Any,
        resource_type: str,
        resource_id: str,
        action: str,
        ip_address: str,
        user_agent: str = "",
        details: Optional[dict] = None,
    ) -> None:
        """
        Log data access operations to both logging system and database.

        Args:
            user: User instance
            resource_type: Type of resource (e.g., 'order', 'user', 'product')
            resource_id: ID of the resource
            action: Action performed (e.g., 'read', 'update', 'delete')
            ip_address: IP address of the request
            user_agent: User agent string
            details: Additional details about the operation

        Example:
            >>> AuditLogger.log_data_access(
            ...     user=user,
            ...     resource_type="order",
            ...     resource_id="123",
            ...     action="read",
            ...     ip_address="192.168.1.1",
            ...     user_agent="Mozilla/5.0..."
            ... )
        """
        # Log to logging system
        logger.info(
            f"Data access: {action} {resource_type} {resource_id}",
            extra={
                "event_type": "data_access",
                "user_id": str(user.id),
                "user_email": user.email if hasattr(user, "email") else None,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "action": action,
                "ip_address": ip_address,
                "details": details or {},
            },
        )

        # Log to database
        try:
            from core.models import AuditLog

            AuditLog.objects.create(
                event_type="data_access",
                user=user,
                action=action,
                resource=f"{resource_type}:{resource_id}",
                success=True,
                ip_address=ip_address,
                user_agent=user_agent,
                details=details or {},
            )
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {e}")

    @staticmethod
    def log_data_modification(
        user: Any,
        resource_type: str,
        resource_id: str,
        action: str,
        changes: dict,
        ip_address: str,
        user_agent: str = "",
    ) -> None:
        """
        Log data modification operations to both logging system and database.

        Args:
            user: User instance
            resource_type: Type of resource (e.g., 'order', 'user', 'product')
            resource_id: ID of the resource
            action: Action performed (e.g., 'create', 'update', 'delete')
            changes: Dictionary of changes made
            ip_address: IP address of the request
            user_agent: User agent string

        Example:
            >>> AuditLogger.log_data_modification(
            ...     user=user,
            ...     resource_type="product",
            ...     resource_id="456",
            ...     action="update",
            ...     changes={"price": {"old": 100, "new": 120}},
            ...     ip_address="192.168.1.1",
            ...     user_agent="Mozilla/5.0..."
            ... )
        """
        # Log to logging system
        logger.info(
            f"Data modification: {action} {resource_type} {resource_id}",
            extra={
                "event_type": "data_modification",
                "user_id": str(user.id),
                "user_email": user.email if hasattr(user, "email") else None,
                "resource_type": resource_type,
                "resource_id": resource_id,
                "action": action,
                "changes": changes,
                "ip_address": ip_address,
            },
        )

        # Log to database
        try:
            from core.models import AuditLog

            AuditLog.objects.create(
                event_type="data_modification",
                user=user,
                action=action,
                resource=f"{resource_type}:{resource_id}",
                success=True,
                ip_address=ip_address,
                user_agent=user_agent,
                details={"changes": changes},
            )
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {e}")

    @staticmethod
    def log_admin_action(
        user: Any,
        action: str,
        target_user: Optional[Any] = None,
        details: Optional[dict] = None,
        ip_address: Optional[str] = None,
        user_agent: str = "",
    ) -> None:
        """
        Log administrative actions to both logging system and database.

        Args:
            user: Admin user performing the action
            action: Action performed (e.g., 'user_ban', 'role_assignment')
            target_user: User being affected (if applicable)
            details: Additional action details
            ip_address: IP address of the request
            user_agent: User agent string

        Example:
            >>> AuditLogger.log_admin_action(
            ...     user=admin_user,
            ...     action="user_ban",
            ...     target_user=banned_user,
            ...     details={"reason": "spam"},
            ...     ip_address="192.168.1.1",
            ...     user_agent="Mozilla/5.0..."
            ... )
        """
        # Log to logging system
        logger.info(
            f"Admin action: {action}",
            extra={
                "event_type": "admin_action",
                "admin_user_id": str(user.id),
                "admin_email": user.email if hasattr(user, "email") else None,
                "action": action,
                "target_user_id": str(target_user.id) if target_user else None,
                "target_email": (
                    target_user.email
                    if target_user and hasattr(target_user, "email")
                    else None
                ),
                "details": details or {},
                "ip_address": ip_address,
            },
        )

        # Log to database
        try:
            from core.models import AuditLog

            audit_details = details or {}
            if target_user:
                audit_details["target_user_id"] = str(target_user.id)
                audit_details["target_email"] = getattr(target_user, "email", None)

            AuditLog.objects.create(
                event_type="admin_action",
                user=user,
                action=action,
                success=True,
                ip_address=ip_address or "unknown",
                user_agent=user_agent,
                details=audit_details,
            )
        except Exception as e:
            logger.error(f"Failed to write audit log to database: {e}")


class RequestLogger:
    """
    Middleware-compatible logger for API requests.

    This class can be used as Django middleware to log all API requests
    with method, path, user, status code, and response time.
    """

    def __init__(self, get_response):
        """
        Initialize the middleware.

        Args:
            get_response: Django's get_response callable
        """
        self.get_response = get_response

    def __call__(self, request):
        """
        Process the request and log details.

        Args:
            request: Django request object

        Returns:
            Response object
        """
        start_time = time.time()

        # Process request
        response = self.get_response(request)

        # Calculate duration
        duration = time.time() - start_time

        # Get user info
        user_id = None
        user_email = None
        if hasattr(request, "user") and request.user.is_authenticated:
            user_id = str(request.user.id)
            user_email = getattr(request.user, "email", None)

        # Log request with key details in the message for console output
        logger.info(
            f"API Request: {request.method} {request.path} -> {response.status_code} ({duration * 1000:.1f}ms)",
            extra={
                "event_type": "api_request",
                "method": request.method,
                "path": request.path,
                "user_id": user_id,
                "user_email": user_email,
                "status_code": response.status_code,
                "duration_ms": duration * 1000,
                "ip_address": self._get_client_ip(request),
            },
        )

        return response

    @staticmethod
    def _get_client_ip(request) -> str:
        """
        Extract client IP address from request.

        Args:
            request: Django request object

        Returns:
            Client IP address as string
        """
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return ip
