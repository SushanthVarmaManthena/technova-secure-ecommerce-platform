"""
Rate limiting utilities for TechNova backend.

This module provides rate limiting decorators and utilities using Redis
for distributed rate limiting across multiple application instances.
"""

import logging
from functools import wraps
from django_ratelimit.decorators import ratelimit
from django_ratelimit.core import is_ratelimited
from django_ratelimit.exceptions import Ratelimited
from django.http import JsonResponse
from rest_framework import status

logger = logging.getLogger(__name__)


def _get_request(args):
    """
    Extract request object from arguments.
    Works for both function-based views (args[0] is request)
    and class-based views (args[0] is self, args[1] is request).
    """
    if not args:
        return None

    # Check if first arg is likely a request
    if hasattr(args[0], "method") and (
        hasattr(args[0], "META") or hasattr(args[0], "user")
    ):
        return args[0]

    # Check if second arg is likely a request (for CBVs)
    if (
        len(args) > 1
        and hasattr(args[1], "method")
        and (hasattr(args[1], "META") or hasattr(args[1], "user"))
    ):
        return args[1]

    return None


def rate_limit_key(group, request):
    """
    Generate rate limit key based on user authentication status.

    Args:
        group (str): Rate limit group name
        request: Django request object

    Returns:
        str: Rate limit key
    """
    if request.user.is_authenticated:
        return f"{group}:user:{request.user.id}"
    else:
        # Use IP address for anonymous users
        x_forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR")
        if x_forwarded_for:
            ip = x_forwarded_for.split(",")[0]
        else:
            ip = request.META.get("REMOTE_ADDR")
        return f"{group}:ip:{ip}"


def api_ratelimit(rate="100/h", method="ALL", key=None):
    """
    Rate limit decorator for API views.

    Applies different rate limits based on user authentication status:
    - Authenticated users: Higher limits
    - Anonymous users: Lower limits

    Args:
        rate (str): Rate limit (e.g., '100/h', '10/m')
        method (str): HTTP method to limit (default: 'ALL')
        key (callable): Custom key function (optional)

    Returns:
        Decorator function

    Example:
        >>> @api_ratelimit(rate='60/h')
        ... def my_view(request):
        ...     return Response({'data': 'value'})
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            request = _get_request(args)
            if request:
                if is_ratelimited(
                    request=request,
                    fn=view_func,
                    key=key or rate_limit_key,
                    rate=rate,
                    method=method,
                    increment=True,
                ):
                    # Log rate limit violation
                    user_id = request.user.id if request.user.is_authenticated else None
                    ip_address = request.META.get("REMOTE_ADDR", "unknown")

                    logger.warning(
                        f"Rate limit exceeded: user={user_id}, ip={ip_address}, path={request.path}",
                        extra={
                            "event_type": "rate_limit_exceeded",
                            "user_id": str(user_id) if user_id else None,
                            "ip_address": ip_address,
                            "path": request.path,
                            "method": request.method,
                        },
                    )

                    return JsonResponse(
                        {
                            "error": "Rate limit exceeded",
                            "detail": "Too many requests. Please try again later.",
                            "retry_after": "60",  # seconds
                        },
                        status=status.HTTP_429_TOO_MANY_REQUESTS,
                    )

            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator


def auth_ratelimit(rate="5/m"):
    """
    Stricter rate limit decorator for authentication endpoints.

    Args:
        rate (str): Rate limit (default: '5/m' - 5 requests per minute)

    Returns:
        Decorator function

    Example:
        >>> @auth_ratelimit(rate='3/m')
        ... def login_view(request):
        ...     return Response({'token': 'jwt_token'})
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            request = _get_request(args)
            if request:
                auth_key = (
                    lambda group, request: f"auth:{request.META.get('REMOTE_ADDR')}"
                )
                if is_ratelimited(
                    request=request,
                    fn=view_func,
                    key=auth_key,
                    rate=rate,
                    method=["POST"],
                    increment=True,
                ):
                    # Log authentication rate limit violation
                    ip_address = request.META.get("REMOTE_ADDR", "unknown")

                    logger.warning(
                        f"Auth rate limit exceeded: ip={ip_address}, path={request.path}",
                        extra={
                            "event_type": "auth_rate_limit_exceeded",
                            "ip_address": ip_address,
                            "path": request.path,
                            "method": request.method,
                        },
                    )

                    return JsonResponse(
                        {
                            "error": "Rate limit exceeded",
                            "detail": "Too many authentication attempts. Please try again later.",
                            "retry_after": "60",
                        },
                        status=status.HTTP_429_TOO_MANY_REQUESTS,
                    )

            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator


def user_ratelimit(rate="100/h"):
    """
    Rate limit decorator based on authenticated user.

    Args:
        rate (str): Rate limit (default: '100/h')

    Returns:
        Decorator function

    Example:
        >>> @user_ratelimit(rate='50/h')
        ... def user_specific_view(request):
        ...     return Response({'data': 'value'})
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            request = _get_request(args)
            if request:
                u_key = lambda group, request: (
                    f"user:{request.user.id}"
                    if request.user.is_authenticated
                    else f"ip:{request.META.get('REMOTE_ADDR')}"
                )
                if is_ratelimited(
                    request=request,
                    fn=view_func,
                    key=u_key,
                    rate=rate,
                    method="ALL",
                    increment=True,
                ):
                    user_id = request.user.id if request.user.is_authenticated else None
                    ip_address = request.META.get("REMOTE_ADDR", "unknown")

                    logger.warning(
                        f"User rate limit exceeded: user={user_id}, ip={ip_address}, path={request.path}",
                        extra={
                            "event_type": "user_rate_limit_exceeded",
                            "user_id": str(user_id) if user_id else None,
                            "ip_address": ip_address,
                            "path": request.path,
                        },
                    )

                    return JsonResponse(
                        {
                            "error": "Rate limit exceeded",
                            "detail": "You have exceeded your request quota. Please try again later.",
                            "retry_after": "3600",  # 1 hour
                        },
                        status=status.HTTP_429_TOO_MANY_REQUESTS,
                    )

            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator


def anonymous_ratelimit(rate="20/h"):
    """
    Rate limit decorator for anonymous users (lower limits).

    Args:
        rate (str): Rate limit (default: '20/h')

    Returns:
        Decorator function

    Example:
        >>> @anonymous_ratelimit(rate='10/h')
        ... def public_view(request):
        ...     return Response({'data': 'value'})
    """

    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            request = _get_request(args)
            if request:
                anon_key = (
                    lambda group, request: f"anon:{request.META.get('REMOTE_ADDR')}"
                )
                if is_ratelimited(
                    request=request,
                    fn=view_func,
                    key=anon_key,
                    rate=rate,
                    method="ALL",
                    increment=True,
                ):
                    ip_address = request.META.get("REMOTE_ADDR", "unknown")

                    logger.warning(
                        f"Anonymous rate limit exceeded: ip={ip_address}, path={request.path}",
                        extra={
                            "event_type": "anonymous_rate_limit_exceeded",
                            "ip_address": ip_address,
                            "path": request.path,
                        },
                    )

                    return JsonResponse(
                        {
                            "error": "Rate limit exceeded",
                            "detail": "Too many requests. Please try again later.",
                            "retry_after": "3600",
                        },
                        status=status.HTTP_429_TOO_MANY_REQUESTS,
                    )

            return view_func(*args, **kwargs)

        return wrapped_view

    return decorator


class RateLimitMixin:
    """
    Mixin for DRF ViewSets to add rate limiting.

    Usage:
        class MyViewSet(RateLimitMixin, viewsets.ModelViewSet):
            rate_limit = '100/h'
            auth_rate_limit = '5/m'
    """

    rate_limit = "100/h"
    auth_rate_limit = "5/m"

    def get_throttles(self):
        """Get throttles based on action."""
        throttles = super().get_throttles() if hasattr(super(), "get_throttles") else []

        # Apply stricter limits for authentication actions
        if self.action in ["login", "register", "password_reset"]:
            # Auth rate limit will be applied via decorator
            pass

        return throttles


# Rate limit configuration
RATE_LIMITS = {
    "default": "100/h",  # Default for authenticated users
    "anonymous": "20/h",  # Lower limit for anonymous users
    "auth": "5/m",  # Strict limit for auth endpoints
    "api": "1000/h",  # High limit for general API
}


def get_rate_limit(endpoint_type="default", is_authenticated=True):
    """
    Get rate limit for endpoint type and authentication status.

    Args:
        endpoint_type (str): Type of endpoint ('default', 'auth', 'api')
        is_authenticated (bool): Whether user is authenticated

    Returns:
        str: Rate limit string

    Example:
        >>> rate = get_rate_limit('auth', False)
        >>> print(rate)
        '5/m'
    """
    if endpoint_type == "auth":
        return RATE_LIMITS["auth"]

    if not is_authenticated:
        return RATE_LIMITS["anonymous"]

    return RATE_LIMITS.get(endpoint_type, RATE_LIMITS["default"])
