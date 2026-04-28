"""
Role-Based Access Control (RBAC) service for TechNova backend.

This module provides RBAC operations including role assignment,
permission checking, and role management.
"""

from django.contrib.auth import get_user_model
from django.db import transaction
from core.exceptions import PermissionError as CustomPermissionError, ValidationError
from core.logging import log_service_call, AuditLogger
from accounts.models import Role, Permission, RolePermission, UserRole

User = get_user_model()


class RBACService:
    """Service for role-based access control operations."""

    @staticmethod
    @log_service_call
    def assign_role(user, role_name, assigned_by=None):
        """
        Assign a role to a user.

        Args:
            user: User instance to assign role to
            role_name (str): Name of the role (e.g., 'admin', 'staff', 'customer')
            assigned_by: User instance who is assigning the role (optional)

        Returns:
            UserRole: Created user role assignment

        Raises:
            ValidationError: If role doesn't exist or user already has the role
        """
        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise ValidationError(
                f"Role '{role_name}' does not exist", details={"role": role_name}
            )

        # Check if user already has this role
        if UserRole.objects.filter(user=user, role=role).exists():
            raise ValidationError(
                f"User already has role '{role_name}'",
                details={"user": str(user.id), "role": role_name},
            )

        # Assign role
        user_role = UserRole.objects.create(
            user=user, role=role, assigned_by=assigned_by
        )

        # Log the assignment
        if assigned_by:
            AuditLogger.log_admin_action(
                user=assigned_by,
                action="role_assignment",
                target_user=user,
                details={"role": role_name},
            )

        return user_role

    @staticmethod
    @log_service_call
    def remove_role(user, role_name, removed_by=None):
        """
        Remove a role from a user.

        Args:
            user: User instance to remove role from
            role_name (str): Name of the role to remove
            removed_by: User instance who is removing the role (optional)

        Returns:
            bool: True if role was removed

        Raises:
            ValidationError: If role doesn't exist or user doesn't have the role
        """
        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise ValidationError(
                f"Role '{role_name}' does not exist", details={"role": role_name}
            )

        try:
            user_role = UserRole.objects.get(user=user, role=role)
            user_role.delete()
        except UserRole.DoesNotExist:
            raise ValidationError(
                f"User does not have role '{role_name}'",
                details={"user": str(user.id), "role": role_name},
            )

        # Log the removal
        if removed_by:
            AuditLogger.log_admin_action(
                user=removed_by,
                action="role_removal",
                target_user=user,
                details={"role": role_name},
            )

        return True

    @staticmethod
    @log_service_call
    def check_permission(user, resource, action):
        """
        Check if user has permission for a specific resource and action.

        Args:
            user: User instance
            resource (str): Resource name (e.g., 'order', 'product')
            action (str): Action name (e.g., 'create', 'read', 'update', 'delete')

        Returns:
            bool: True if user has permission, False otherwise
        """
        # Get user's roles
        user_roles = UserRole.objects.filter(user=user).select_related("role")

        if not user_roles.exists():
            return False

        # Get permissions for user's roles
        role_ids = [ur.role.id for ur in user_roles]
        has_permission = RolePermission.objects.filter(
            role_id__in=role_ids,
            permission__resource=resource,
            permission__action=action,
        ).exists()

        # Log permission check
        AuditLogger.log_permission_check(
            user=user, resource=resource, action=action, granted=has_permission
        )

        return has_permission

    @staticmethod
    @log_service_call
    def has_role(user, role_name):
        """
        Check if user has a specific role.

        Args:
            user: User instance
            role_name (str): Name of the role to check

        Returns:
            bool: True if user has the role, False otherwise
        """
        return UserRole.objects.filter(user=user, role__name=role_name).exists()

    @staticmethod
    @log_service_call
    def get_user_roles(user):
        """
        Get all roles assigned to a user.

        Args:
            user: User instance

        Returns:
            QuerySet: User's roles
        """
        return Role.objects.filter(user_roles__user=user).distinct()

    @staticmethod
    @log_service_call
    def get_user_permissions(user):
        """
        Get all permissions for a user based on their roles.

        Args:
            user: User instance

        Returns:
            QuerySet: User's permissions
        """
        user_roles = UserRole.objects.filter(user=user).values_list(
            "role_id", flat=True
        )

        return Permission.objects.filter(
            role_permissions__role_id__in=user_roles
        ).distinct()

    @staticmethod
    @log_service_call
    @transaction.atomic
    def create_role_with_permissions(role_name, description, permission_codenames):
        """
        Create a new role and assign permissions to it.

        Args:
            role_name (str): Name of the role
            description (str): Role description
            permission_codenames (list): List of permission codenames to assign

        Returns:
            Role: Created role instance

        Raises:
            ValidationError: If role already exists or permissions don't exist
        """
        if Role.objects.filter(name=role_name).exists():
            raise ValidationError(
                f"Role '{role_name}' already exists", details={"role": role_name}
            )

        # Create role
        role = Role.objects.create(name=role_name, description=description)

        # Assign permissions
        for codename in permission_codenames:
            try:
                permission = Permission.objects.get(codename=codename)
                RolePermission.objects.create(role=role, permission=permission)
            except Permission.DoesNotExist:
                # Rollback will happen automatically due to transaction.atomic
                raise ValidationError(
                    f"Permission '{codename}' does not exist",
                    details={"permission": codename},
                )

        return role

    @staticmethod
    @log_service_call
    def add_permission_to_role(role_name, permission_codename):
        """
        Add a permission to a role.

        Args:
            role_name (str): Name of the role
            permission_codename (str): Permission codename

        Returns:
            RolePermission: Created role permission

        Raises:
            ValidationError: If role or permission doesn't exist
        """
        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise ValidationError(
                f"Role '{role_name}' does not exist", details={"role": role_name}
            )

        try:
            permission = Permission.objects.get(codename=permission_codename)
        except Permission.DoesNotExist:
            raise ValidationError(
                f"Permission '{permission_codename}' does not exist",
                details={"permission": permission_codename},
            )

        # Check if already exists
        if RolePermission.objects.filter(role=role, permission=permission).exists():
            raise ValidationError(
                f"Role '{role_name}' already has permission '{permission_codename}'",
                details={"role": role_name, "permission": permission_codename},
            )

        return RolePermission.objects.create(role=role, permission=permission)

    @staticmethod
    @log_service_call
    def remove_permission_from_role(role_name, permission_codename):
        """
        Remove a permission from a role.

        Args:
            role_name (str): Name of the role
            permission_codename (str): Permission codename

        Returns:
            bool: True if permission was removed

        Raises:
            ValidationError: If role or permission doesn't exist
        """
        try:
            role = Role.objects.get(name=role_name)
        except Role.DoesNotExist:
            raise ValidationError(
                f"Role '{role_name}' does not exist", details={"role": role_name}
            )

        try:
            permission = Permission.objects.get(codename=permission_codename)
        except Permission.DoesNotExist:
            raise ValidationError(
                f"Permission '{permission_codename}' does not exist",
                details={"permission": permission_codename},
            )

        deleted_count, _ = RolePermission.objects.filter(
            role=role, permission=permission
        ).delete()

        if deleted_count == 0:
            raise ValidationError(
                f"Role '{role_name}' does not have permission '{permission_codename}'",
                details={"role": role_name, "permission": permission_codename},
            )

        return True
