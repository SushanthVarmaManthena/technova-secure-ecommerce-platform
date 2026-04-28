"""
Custom exception hierarchy for TechNova backend.

This module defines custom exception classes for different error categories,
providing consistent error handling across the application.
"""


class APIException(Exception):
    """
    Base exception for all API errors.

    All custom exceptions should inherit from this class to ensure
    consistent error handling and response formatting.

    Attributes:
        status_code (int): HTTP status code for the error
        default_message (str): Default error message
        error_code (str): Machine-readable error code
        message (str): Human-readable error message
        details (dict): Additional error context and details
    """

    status_code = 500
    default_message = "An error occurred"
    error_code = "INTERNAL_ERROR"

    def __init__(self, message=None, details=None):
        """
        Initialize API exception.

        Args:
            message (str, optional): Custom error message. Defaults to default_message.
            details (dict, optional): Additional error details. Defaults to empty dict.
        """
        self.message = message or self.default_message
        self.details = details or {}
        super().__init__(self.message)


class ValidationError(APIException):
    """
    Raised when data validation fails.

    This exception should be raised when input data doesn't meet
    validation requirements (e.g., invalid format, missing required fields).

    Example:
        >>> raise ValidationError(
        ...     "Invalid email format",
        ...     details={"field": "email", "value": "invalid"}
        ... )
    """

    status_code = 400
    default_message = "Validation error"
    error_code = "VALIDATION_ERROR"


class AuthenticationError(APIException):
    """
    Raised when authentication fails.

    This exception should be raised when user credentials are invalid,
    tokens are expired, or authentication is required but not provided.

    Example:
        >>> raise AuthenticationError("Invalid credentials")
    """

    status_code = 401
    default_message = "Authentication failed"
    error_code = "AUTHENTICATION_ERROR"


class PermissionError(APIException):
    """
    Raised when user lacks required permissions.

    This exception should be raised when an authenticated user attempts
    to access a resource or perform an action they don't have permission for.

    Example:
        >>> raise PermissionError(
        ...     "Insufficient permissions",
        ...     details={"resource": "order", "action": "delete"}
        ... )
    """

    status_code = 403
    default_message = "Permission denied"
    error_code = "PERMISSION_DENIED"


class NotFoundError(APIException):
    """
    Raised when requested resource doesn't exist.

    This exception should be raised when a requested resource
    (e.g., user, product, order) cannot be found in the database.

    Example:
        >>> raise NotFoundError(
        ...     "Product not found",
        ...     details={"product_id": "123"}
        ... )
    """

    status_code = 404
    default_message = "Resource not found"
    error_code = "NOT_FOUND"


class BusinessLogicError(APIException):
    """
    Raised when business rule is violated.

    This exception should be raised when an operation violates
    business logic rules (e.g., insufficient inventory, invalid state transition).

    Example:
        >>> raise BusinessLogicError(
        ...     "Insufficient inventory",
        ...     details={"product_id": "123", "requested": 10, "available": 5}
        ... )
    """

    status_code = 422
    default_message = "Business logic error"
    error_code = "BUSINESS_LOGIC_ERROR"


class RateLimitError(APIException):
    """
    Raised when rate limit is exceeded.

    This exception should be raised when a user or IP address
    exceeds the configured rate limit for an endpoint.

    Example:
        >>> raise RateLimitError(
        ...     "Rate limit exceeded",
        ...     details={"retry_after": 60}
        ... )
    """

    status_code = 429
    default_message = "Rate limit exceeded"
    error_code = "RATE_LIMIT_EXCEEDED"
