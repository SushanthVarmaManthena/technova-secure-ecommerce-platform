"""
Tests for custom exception hierarchy.

This module tests that custom exceptions are properly defined and
can be raised with appropriate status codes and error details.
"""

from django.test import TestCase
from core.exceptions import (
    APIException,
    ValidationError,
    AuthenticationError,
    PermissionError,
    NotFoundError,
    BusinessLogicError,
    RateLimitError,
)


class TestAPIException(TestCase):
    """Test base APIException class."""
    
    def test_default_initialization(self):
        """Test exception with default values."""
        exc = APIException()
        self.assertEqual(exc.message, "An error occurred")
        self.assertEqual(exc.details, {})
        self.assertEqual(exc.status_code, 500)
        self.assertEqual(exc.error_code, "INTERNAL_ERROR")
    
    def test_custom_message(self):
        """Test exception with custom message."""
        exc = APIException(message="Custom error")
        self.assertEqual(exc.message, "Custom error")
        self.assertEqual(exc.details, {})
    
    def test_custom_details(self):
        """Test exception with custom details."""
        details = {"field": "email", "reason": "invalid"}
        exc = APIException(details=details)
        self.assertEqual(exc.details, details)


class TestValidationError(TestCase):
    """Test ValidationError exception."""
    
    def test_status_code(self):
        """Test ValidationError has correct status code."""
        exc = ValidationError()
        self.assertEqual(exc.status_code, 400)
        self.assertEqual(exc.error_code, "VALIDATION_ERROR")
    
    def test_with_field_details(self):
        """Test ValidationError with field-specific details."""
        exc = ValidationError(
            message="Invalid email format",
            details={"field": "email", "value": "invalid"}
        )
        self.assertEqual(exc.message, "Invalid email format")
        self.assertEqual(exc.details["field"], "email")


class TestAuthenticationError(TestCase):
    """Test AuthenticationError exception."""
    
    def test_status_code(self):
        """Test AuthenticationError has correct status code."""
        exc = AuthenticationError()
        self.assertEqual(exc.status_code, 401)
        self.assertEqual(exc.error_code, "AUTHENTICATION_ERROR")
    
    def test_custom_message(self):
        """Test AuthenticationError with custom message."""
        exc = AuthenticationError(message="Invalid credentials")
        self.assertEqual(exc.message, "Invalid credentials")


class TestPermissionError(TestCase):
    """Test PermissionError exception."""
    
    def test_status_code(self):
        """Test PermissionError has correct status code."""
        exc = PermissionError()
        self.assertEqual(exc.status_code, 403)
        self.assertEqual(exc.error_code, "PERMISSION_DENIED")
    
    def test_with_resource_details(self):
        """Test PermissionError with resource and action details."""
        exc = PermissionError(
            message="Insufficient permissions",
            details={"resource": "order", "action": "delete"}
        )
        self.assertEqual(exc.details["resource"], "order")
        self.assertEqual(exc.details["action"], "delete")


class TestNotFoundError(TestCase):
    """Test NotFoundError exception."""
    
    def test_status_code(self):
        """Test NotFoundError has correct status code."""
        exc = NotFoundError()
        self.assertEqual(exc.status_code, 404)
        self.assertEqual(exc.error_code, "NOT_FOUND")
    
    def test_with_resource_id(self):
        """Test NotFoundError with resource ID."""
        exc = NotFoundError(
            message="Product not found",
            details={"product_id": "123"}
        )
        self.assertEqual(exc.message, "Product not found")
        self.assertEqual(exc.details["product_id"], "123")


class TestBusinessLogicError(TestCase):
    """Test BusinessLogicError exception."""
    
    def test_status_code(self):
        """Test BusinessLogicError has correct status code."""
        exc = BusinessLogicError()
        self.assertEqual(exc.status_code, 422)
        self.assertEqual(exc.error_code, "BUSINESS_LOGIC_ERROR")
    
    def test_with_inventory_details(self):
        """Test BusinessLogicError with inventory details."""
        exc = BusinessLogicError(
            message="Insufficient inventory",
            details={"product_id": "123", "requested": 10, "available": 5}
        )
        self.assertEqual(exc.details["requested"], 10)
        self.assertEqual(exc.details["available"], 5)


class TestRateLimitError(TestCase):
    """Test RateLimitError exception."""
    
    def test_status_code(self):
        """Test RateLimitError has correct status code."""
        exc = RateLimitError()
        self.assertEqual(exc.status_code, 429)
        self.assertEqual(exc.error_code, "RATE_LIMIT_EXCEEDED")
    
    def test_with_retry_after(self):
        """Test RateLimitError with retry_after detail."""
        exc = RateLimitError(
            message="Rate limit exceeded",
            details={"retry_after": 60}
        )
        self.assertEqual(exc.details["retry_after"], 60)
