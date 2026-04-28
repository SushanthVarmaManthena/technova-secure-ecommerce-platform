"""
Middleware components for TechNova backend.

This module provides middleware for exception handling, request tracking,
and other cross-cutting concerns.
"""

import logging
import uuid
from django.http import JsonResponse
from django.utils import timezone
from django.conf import settings
from rest_framework.views import exception_handler
from rest_framework.response import Response
from core.exceptions import APIException

logger = logging.getLogger(__name__)


class ApiJsonErrorMiddleware:
    """
    Ensure API errors are always JSON, even when DEBUG=True.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        if self._is_api_request(request) and response.status_code == 404:
            return self._json_error_response(
                404,
                "NOT_FOUND",
                "Endpoint not found",
            )

        return response

    def process_exception(self, request, exception):
        if not self._is_api_request(request):
            return None

        logger.exception(
            "API Exception: %s %s",
            request.method,
            request.path,
            extra={
                "event_type": "api_exception",
                "method": request.method,
                "path": request.path,
                "ip_address": self._get_client_ip(request),
            },
        )

        message = "An unexpected error occurred"
        if settings.DEBUG:
            message = str(exception) or message

        return self._json_error_response(
            500,
            "INTERNAL_ERROR",
            message,
        )

    def _is_api_request(self, request):
        return request.path.startswith("/api/")

    @staticmethod
    def _get_client_ip(request) -> str:
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            return x_forwarded_for.split(",")[0]
        return request.META.get("REMOTE_ADDR")

    def _json_error_response(self, status_code, code, message, details=None):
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


def custom_exception_handler(exc, context):
    """
    Global exception handler for consistent error responses.

    This handler converts all exceptions into standardized JSON responses
    with consistent structure including error code, message, details,
    timestamp, and request ID for tracking.

    Args:
        exc (Exception): The exception that was raised
        context (dict): Context information including request and view

    Returns:
        Response: DRF Response object with error details

    Example Response:
        {
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Invalid email format",
                "details": {"field": "email"},
                "timestamp": "2024-03-11T10:30:00Z",
                "request_id": "uuid"
            }
        }
    """

    # Generate request ID for tracking
    request_id = str(uuid.uuid4())

    # Handle custom API exceptions
    if isinstance(exc, APIException):
        # Don't log tracebacks for client errors (4xx) - they are expected
        if exc.status_code >= 400 and exc.status_code < 500:
            logger.warning(
                f"API Exception: {exc.error_code} - {exc.message}",
                extra={
                    "error_code": exc.error_code,
                    "error_details": exc.details,
                    "request_id": request_id,
                },
            )
        else:
            # Log full traceback for server errors (5xx)
            logger.error(
                f"API Exception: {exc.error_code} - {exc.message}",
                extra={
                    "error_code": exc.error_code,
                    "error_details": exc.details,
                    "request_id": request_id,
                },
                exc_info=True,
            )

        return Response(
            {
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details,
                    "timestamp": timezone.now().isoformat(),
                    "request_id": request_id,
                }
            },
            status=exc.status_code,
        )

    # Handle Django/DRF exceptions
    response = exception_handler(exc, context)

    if response is not None:
        # Don't log expected exceptions that are normal application behavior
        expected_exceptions = (
            "NotAuthenticated",
            "AuthenticationFailed",
            "InvalidToken",
            "TokenError",
            "ValidationError",  # Validation errors from JWT refresh, etc.
            "PermissionDenied",
        )

        exc_type = type(exc).__name__
        if exc_type not in expected_exceptions:
            logger.error(
                f"Unhandled exception: {exc_type}",
                extra={
                    "exception_type": exc_type,
                    "error_message": str(exc),
                    "request_id": request_id,
                },
                exc_info=True,
            )
        else:
            # Log expected exceptions at debug level for troubleshooting
            logger.debug(
                f"Expected exception: {exc_type} - {exc}",
                extra={"exception_type": exc_type, "request_id": request_id},
            )

        # Wrap DRF error response in our standard format
        error_code_map = {
            400: "VALIDATION_ERROR",
            401: "AUTHENTICATION_ERROR",
            403: "PERMISSION_DENIED",
            404: "NOT_FOUND",
            405: "METHOD_NOT_ALLOWED",
            429: "RATE_LIMIT_EXCEEDED",
        }
        error_code = error_code_map.get(response.status_code, "INTERNAL_ERROR")

        # Extract message and details from response data properly
        if isinstance(response.data, dict):
            # Handle dict response (e.g., {"detail": "message"})
            message = response.data.get("detail", str(exc))
            # Exclude 'detail' from details to avoid duplication
            details = {k: v for k, v in response.data.items() if k != "detail"}
            if not details:
                details = {}
        elif isinstance(response.data, list):
            # Handle list response (e.g., validation errors)
            message = str(exc)
            details = {"errors": response.data}
        else:
            # Handle other responses (e.g., string)
            message = str(exc)
            details = {"detail": str(response.data)}

        response.data = {
            "error": {
                "code": error_code,
                "message": message,
                "details": details,
                "timestamp": timezone.now().isoformat(),
                "request_id": request_id,
            }
        }
    else:
        # Unhandled exception - log and return generic error
        logger.critical(
            f"Unhandled exception: {type(exc).__name__}",
            extra={
                "exception_type": type(exc).__name__,
                "exception_message": str(exc),
                "request_id": request_id,
            },
            exc_info=True,
        )

        response = Response(
            {
                "error": {
                    "code": "INTERNAL_ERROR",
                    "message": "An unexpected error occurred",
                    "details": {},
                    "timestamp": timezone.now().isoformat(),
                    "request_id": request_id,
                }
            },
            status=500,
        )

    return response
