"""
Custom JWT authentication backend for TechNova.

This module provides cookie-based JWT authentication for the REST API,
allowing tokens to be stored in httpOnly cookies instead of the
Authorization header for improved security.
"""

from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
from django.conf import settings


class CookieJWTAuthentication(JWTAuthentication):
    """
    JWT authentication that reads tokens from httpOnly cookies.

    Extends the default JWTAuthentication to first check for the access
    token in cookies (using the AUTH_COOKIE setting), then falls back to
    the standard Authorization header if no cookie is found.

    Configuration:
        SIMPLE_JWT['AUTH_COOKIE']: Name of the cookie storing the access token
    """

    def authenticate(self, request):
        """
        Authenticate the request using JWT from cookie or Authorization header.

        Args:
            request: Django REST framework request object

        Returns:
            tuple: (user, validated_token) if authenticated, None otherwise
        """
        header = self.get_header(request)

        if header is None:
            raw_token = request.COOKIES.get(settings.SIMPLE_JWT["AUTH_COOKIE"]) or None
        else:
            raw_token = self.get_raw_token(header)

        if raw_token is None:
            return None

        try:
            validated_token = self.get_validated_token(raw_token)
        except (InvalidToken, TokenError):
            # Gracefully ignore stale/invalid tokens and continue as anonymous.
            # This prevents public endpoints (e.g. /auth/login/) from failing
            # before their view logic runs.
            return None
        return self.get_user(validated_token), validated_token
