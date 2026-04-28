"""
WebSocket authentication and rate limiting middleware for TechNova.

This module provides JWT authentication for WebSocket connections,
rate limiting, and connection logging.
"""

import logging
from urllib.parse import parse_qs
from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from django.contrib.auth.models import AnonymousUser
from django.core.cache import cache
from django.conf import settings
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError, InvalidToken

logger = logging.getLogger(__name__)


class JWTAuthMiddleware(BaseMiddleware):
    """
    JWT authentication middleware for WebSocket connections.

    Authenticates WebSocket connections using JWT tokens passed in the
    query string or cookies. Sets the user in the scope for downstream
    consumers.

    Example:
        ws://localhost:8000/ws/notifications/?token=<jwt_token>
        or
        ws://localhost:8000/ws/notifications/ (with JWT in cookies)
    """

    async def __call__(self, scope, receive, send):
        """
        Authenticate the WebSocket connection.

        Args:
            scope (dict): ASGI scope dictionary
            receive (callable): ASGI receive callable
            send (callable): ASGI send callable

        Returns:
            Coroutine: The inner application
        """
        # Get token from query string or cookies
        token = None

        # Try query string first
        query_string = scope.get("query_string", b"").decode()
        if query_string:
            params = parse_qs(query_string)
            token = params.get("token", [None])[0]

        # Try cookies if no token in query string
        if not token:
            cookies = self.get_cookies(scope)
            token = cookies.get("access_token")

        # Authenticate user
        if token:
            try:
                access_token = AccessToken(token)
                user = await self.get_user_from_token(access_token)
                scope["user"] = user

                # Log successful authentication
                client_ip = self.get_client_ip(scope)
                logger.info(
                    f"WebSocket authenticated: user={user.id}, ip={client_ip}",
                    extra={
                        "event_type": "websocket_auth",
                        "user_id": str(user.id),
                        "ip_address": client_ip,
                        "success": True,
                    },
                )
            except (TokenError, InvalidToken) as e:
                scope["user"] = AnonymousUser()
                client_ip = self.get_client_ip(scope)
                logger.warning(
                    f"WebSocket authentication failed: {e}, ip={client_ip}",
                    extra={
                        "event_type": "websocket_auth",
                        "ip_address": client_ip,
                        "success": False,
                        "error": str(e),
                    },
                )
        else:
            scope["user"] = AnonymousUser()

        return await super().__call__(scope, receive, send)

    @database_sync_to_async
    def get_user_from_token(self, access_token):
        """
        Get user from JWT access token.

        Args:
            access_token (AccessToken): JWT access token

        Returns:
            User: Authenticated user

        Raises:
            TokenError: If token is invalid
        """
        from accounts.models import User

        user_id = access_token["user_id"]
        return User.objects.get(id=user_id)

    def get_client_ip(self, scope):
        """
        Extract client IP address from scope.

        Args:
            scope (dict): ASGI scope dictionary

        Returns:
            str: Client IP address
        """
        headers = dict(scope.get("headers", []))

        # Check X-Forwarded-For header
        forwarded_for = headers.get(b"x-forwarded-for")
        if forwarded_for:
            return forwarded_for.decode().split(",")[0].strip()

        # Check X-Real-IP header
        real_ip = headers.get(b"x-real-ip")
        if real_ip:
            return real_ip.decode()

        # Fall back to client address
        client = scope.get("client")
        if client:
            return client[0]

        return "unknown"

    def get_cookies(self, scope):
        """
        Extract cookies from scope headers.

        Args:
            scope (dict): ASGI scope dictionary

        Returns:
            dict: Cookie key-value pairs
        """
        headers = scope.get("headers", [])
        cookie_header = None

        for key, value in headers:
            if key == b"cookie":
                cookie_header = value.decode("latin-1")
                break

        if not cookie_header:
            return {}

        # Parse cookie header
        cookies = {}
        for part in cookie_header.split(";"):
            part = part.strip()
            if "=" in part:
                key, value = part.split("=", 1)
                cookies[key.strip()] = value.strip()

        return cookies


class RateLimitMiddleware(BaseMiddleware):
    """
    Rate limiting middleware for WebSocket connections.

    Limits the number of WebSocket connections per user within a time window.
    Uses Redis for distributed rate limiting.

    Configuration:
        - Max connections per user: 5
        - Time window: 60 seconds
    """

    MAX_CONNECTIONS = 5
    TIME_WINDOW = 60  # seconds

    async def __call__(self, scope, receive, send):
        """
        Check rate limit before allowing connection.

        Args:
            scope (dict): ASGI scope dictionary
            receive (callable): ASGI receive callable
            send (callable): ASGI send callable

        Returns:
            Coroutine: The inner application or rejection
        """
        user = scope.get("user")
        client_ip = self.get_client_ip(scope)

        # Local development often reconnects websockets frequently (HMR/tab refresh).
        # Avoid noisy false positives on localhost while DEBUG is enabled.
        if settings.DEBUG and client_ip in {"127.0.0.1", "::1", "localhost"}:
            return await super().__call__(scope, receive, send)

        if user and not user.is_anonymous:
            # Check rate limit
            is_allowed = await self.check_rate_limit(user, client_ip)

            if not is_allowed:
                logger.warning(
                    f"WebSocket rate limit exceeded: user={user.id}, ip={client_ip}",
                    extra={
                        "event_type": "websocket_rate_limit",
                        "user_id": str(user.id),
                        "ip_address": client_ip,
                    },
                )

                # Close connection with rate limit error
                await send(
                    {
                        "type": "websocket.close",
                        "code": 1008,  # Policy violation
                    }
                )
                return

        return await super().__call__(scope, receive, send)

    @database_sync_to_async
    def check_rate_limit(self, user, client_ip):
        """
        Check if user has exceeded rate limit.

        Args:
            user (User): User instance

        Returns:
            bool: True if allowed, False if rate limit exceeded
        """
        cache_key = f"ws_rate_limit:{user.id}:{client_ip}"

        # Get current connection count
        count = cache.get(cache_key, 0)

        if count >= self.MAX_CONNECTIONS:
            return False

        # Increment count while preserving TTL window.
        if count == 0:
            cache.set(cache_key, 1, self.TIME_WINDOW)
        else:
            try:
                cache.incr(cache_key)
            except ValueError:
                cache.set(cache_key, count + 1, self.TIME_WINDOW)
        return True

    def get_client_ip(self, scope):
        """
        Extract client IP address from scope.

        Args:
            scope (dict): ASGI scope dictionary

        Returns:
            str: Client IP address
        """
        headers = dict(scope.get("headers", []))

        forwarded_for = headers.get(b"x-forwarded-for")
        if forwarded_for:
            return forwarded_for.decode().split(",")[0].strip()

        real_ip = headers.get(b"x-real-ip")
        if real_ip:
            return real_ip.decode()

        client = scope.get("client")
        if client:
            return client[0]

        return "unknown"


def JWTAuthMiddlewareStack(inner):
    """
    Stack JWT authentication and rate limiting middleware.

    Args:
        inner: Inner ASGI application

    Returns:
        Middleware stack with JWT auth and rate limiting

    Example:
        application = JWTAuthMiddlewareStack(
            URLRouter(websocket_urlpatterns)
        )
    """
    return JWTAuthMiddleware(RateLimitMiddleware(inner))
