"""
Security middleware for media file serving.

This middleware adds security headers and content validation for media files
to prevent XSS attacks and other security issues.
"""

import logging
from django.http import HttpResponse
from django.conf import settings
from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger(__name__)


class MediaSecurityMiddleware(MiddlewareMixin):
    """
    Middleware to add security headers when serving media files.
    """

    def process_response(self, request, response):
        """Add security headers to media file responses."""

        # Check if this is a media file request
        if self._is_media_request(request):
            self._add_security_headers(response)
            self._validate_content_type(response)

        return response

    def _is_media_request(self, request):
        """Check if the request is for a media file."""
        media_url = getattr(settings, "MEDIA_URL", "/media/")
        return request.path.startswith(media_url)

    def _add_security_headers(self, response):
        """Add security headers to prevent XSS and other attacks."""

        # Prevent content type sniffing
        response["X-Content-Type-Options"] = "nosniff"

        # Prevent framing (clickjacking protection)
        response["X-Frame-Options"] = "DENY"

        # XSS protection
        response["X-XSS-Protection"] = "1; mode=block"

        # Content Security Policy for media files
        response["Content-Security-Policy"] = (
            "default-src 'none'; img-src 'self'; media-src 'self'; object-src 'none';"
        )

        # Referrer policy
        response["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Cache control for media files
        response["Cache-Control"] = "public, max-age=31536000"  # 1 year

        # Prevent execution of files as scripts
        response["Content-Disposition"] = "inline"

    def _validate_content_type(self, response):
        """Validate and sanitize content type headers."""

        content_type = response.get("Content-Type", "")

        # Ensure image files have proper content types
        if content_type.startswith("image/"):
            # Allow standard image types
            allowed_image_types = [
                "image/jpeg",
                "image/png",
                "image/gif",
                "image/webp",
                "image/svg+xml",
                "image/bmp",
            ]

            if content_type not in allowed_image_types:
                logger.warning(f"Suspicious image content type: {content_type}")
                # Force to application/octet-stream for safety
                response["Content-Type"] = "application/octet-stream"

        # Block potentially dangerous content types
        dangerous_types = [
            "text/html",
            "application/javascript",
            "text/javascript",
            "application/x-javascript",
            "text/vbscript",
            "application/x-shockwave-flash",
        ]

        if any(dangerous_type in content_type for dangerous_type in dangerous_types):
            logger.warning(f"Blocked dangerous content type: {content_type}")
            response["Content-Type"] = "application/octet-stream"
            response["Content-Disposition"] = "attachment"  # Force download


class MediaUploadSecurityMiddleware(MiddlewareMixin):
    """
    Middleware to add security checks for media uploads.
    """

    def process_request(self, request):
        """Add security checks for upload requests."""

        # Check if this is an upload request
        if self._is_upload_request(request):
            return self._validate_upload_request(request)

        return None

    def _is_upload_request(self, request):
        """Check if the request is a media upload."""
        if request.method not in ["POST", "PUT", "PATCH"]:
            return False

        # Check for media upload endpoints
        upload_paths = [
            "/api/v1/media/admin/images/",
            "/api/v1/media/admin/files/",
            "/api/v1/media/admin/images/bulk/",
        ]

        return any(request.path.startswith(path) for path in upload_paths)

    def _validate_upload_request(self, request):
        """Validate upload request for security issues."""

        # Check content length
        content_length = request.META.get("CONTENT_LENGTH")
        if content_length:
            try:
                content_length = int(content_length)
                max_size = getattr(settings, "MEDIA_ENHANCEMENT", {}).get(
                    "MAX_IMAGE_SIZE", 10 * 1024 * 1024
                )

                if content_length > max_size * 2:  # Allow some overhead for multipart
                    logger.warning(f"Upload request too large: {content_length} bytes")
                    return HttpResponse(
                        "Request too large", status=413, content_type="text/plain"
                    )
            except ValueError:
                pass

        # Check for suspicious headers
        suspicious_headers = ["X-Forwarded-For", "X-Real-IP", "X-Originating-IP"]

        for header in suspicious_headers:
            value = request.META.get(f'HTTP_{header.upper().replace("-", "_")}')
            if value and self._is_suspicious_ip(value):
                logger.warning(f"Suspicious IP in {header}: {value}")

        return None

    def _is_suspicious_ip(self, ip_value):
        """Check if IP value looks suspicious."""
        # Basic checks for obviously malicious IPs
        suspicious_patterns = [
            "127.0.0.1",
            "localhost",
            "0.0.0.0",
            "<script",
            "javascript:",
            "data:",
        ]

        return any(pattern in ip_value.lower() for pattern in suspicious_patterns)
