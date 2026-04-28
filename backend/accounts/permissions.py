"""
Permission decorators and mixins for RBAC.

This module provides decorators for views and mixins for services
to enforce role-based access control.
"""

from functools import wraps
from rest_framework.permissions import BasePermission
from core.exceptions import PermissionError as CustomPermissionError
from accounts.services.rbac_service import RBACService


def require_permission(resource, action):
    """
    Decorator to require specific permission for a view function.

    Args:
        resource (str): Resource name (e.g., 'order', 'product')
        action (str): Action name (e.g., 'create', 'read', 'update', 'delete')

    Example:
        >>> @require_permission('order', 'delete')
        ... def delete_order(request, order_id):
        ...     # Implementation
        ...     pass
    """

    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                raise CustomPermissionError(
                    "Authentication required",
                    details={"resource": resource, "action": action},
                )

            if not RBACService.check_permission(request.user, resource, action):
                raise CustomPermissionError(
                    f"Permission denied: {action} on {resource}",
                    details={"resource": resource, "action": action},
                )

            return func(request, *args, **kwargs)

        return wrapper

    return decorator


def require_role(role_name):
    """
    Decorator to require specific role for a view function.

    Args:
        role_name (str): Name of the required role

    Example:
        >>> @require_role('admin')
        ... def admin_dashboard(request):
        ...     # Implementation
        ...     pass
    """

    def decorator(func):
        @wraps(func)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                raise CustomPermissionError(
                    "Authentication required", details={"required_role": role_name}
                )

            if not RBACService.has_role(request.user, role_name):
                raise CustomPermissionError(
                    f"Role required: {role_name}", details={"required_role": role_name}
                )

            return func(request, *args, **kwargs)

        return wrapper

    return decorator


class HasPermission(BasePermission):
    """
    DRF permission class to check if user has specific permission.

    Usage in views:
        permission_classes = [HasPermission]
        required_permission = ('order', 'create')
    """

    def has_permission(self, request, view):
        """Check if user has the required permission."""
        if not request.user.is_authenticated:
            return False

        # Get required permission from view
        if not hasattr(view, "required_permission"):
            return False

        resource, action = view.required_permission
        return RBACService.check_permission(request.user, resource, action)


class HasRole(BasePermission):
    """
    DRF permission class to check if user has specific role.

    Usage in views:
        permission_classes = [HasRole]
        required_role = 'admin'
    """

    def has_permission(self, request, view):
        """Check if user has the required role."""
        if not request.user.is_authenticated:
            return False

        # Get required role from view
        if not hasattr(view, "required_role"):
            return False

        return RBACService.has_role(request.user, view.required_role)


class IsAdmin(BasePermission):
    """
    DRF permission class to check if user has admin role.
    """

    def has_permission(self, request, view):
        """Check if user is an admin."""
        if not request.user.is_authenticated:
            return False

        return RBACService.has_role(request.user, "admin")


class IsStaff(BasePermission):
    """
    DRF permission class to check if user has staff role.
    """

    def has_permission(self, request, view):
        """Check if user is staff."""
        if not request.user.is_authenticated:
            return False

        return RBACService.has_role(request.user, "staff")


class PermissionMixin:
    """
    Mixin for service classes to check permissions.

    Example:
        >>> class OrderService(PermissionMixin):
        ...     def delete_order(self, user, order_id):
        ...         self.check_permission(user, 'order', 'delete')
        ...         # Implementation
    """

    @staticmethod
    def check_permission(user, resource, action):
        """
        Check if user has permission and raise exception if not.

        Args:
            user: User instance
            resource (str): Resource name
            action (str): Action name

        Raises:
            CustomPermissionError: If user doesn't have permission
        """
        if not RBACService.check_permission(user, resource, action):
            raise CustomPermissionError(
                f"Permission denied: {action} on {resource}",
                details={"resource": resource, "action": action},
            )

    @staticmethod
    def check_role(user, role_name):
        """
        Check if user has role and raise exception if not.

        Args:
            user: User instance
            role_name (str): Role name

        Raises:
            CustomPermissionError: If user doesn't have role
        """
        if not RBACService.has_role(user, role_name):
            raise CustomPermissionError(
                f"Role required: {role_name}", details={"required_role": role_name}
            )
