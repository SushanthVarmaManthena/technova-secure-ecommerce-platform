"""
User management service for TechNova backend.

This module provides user CRUD and admin management operations.
"""

import logging
from django.contrib.auth import get_user_model
from django.db.models import QuerySet
from core.exceptions import ValidationError

logger = logging.getLogger(__name__)

User = get_user_model()


class UserService:
    """
    Service for user management operations.

    Covers profile updates, admin listing/filtering, activation toggling,
    role assignment, and bulk operations.
    """

    # ── Basic CRUD ────────────────────────────────────────────────────────────

    @staticmethod
    def create_user(data: dict) -> User:  # type: ignore
        """
        Create a new user account.

        Args:
            data (dict): email, password, first_name, last_name

        Returns:
            User: Created user instance
        """
        return User.objects.create_user(
            email=data["email"],
            password=data["password"],
            first_name=data.get("first_name", ""),
            last_name=data.get("last_name", ""),
        )

    @staticmethod
    def get_user_by_id(user_id) -> User:
        """
        Retrieve a user by their ID.

        Args:
            user_id (UUID): User's unique identifier

        Returns:
            User: User instance

        Raises:
            User.DoesNotExist: If no user with the given ID exists
        """
        return User.objects.get(id=user_id)

    @staticmethod
    def get_user_by_email(email: str) -> User:
        """
        Retrieve a user by email address.

        Args:
            email (str): User email

        Returns:
            User: User instance

        Raises:
            User.DoesNotExist: If no user with the given email exists
        """
        return User.objects.get(email=email)

    @staticmethod
    def update_profile(user: User, data: dict) -> User:
        """
        Update user profile fields.

        Args:
            user (User): User instance to update
            data (dict): Field names and values to update

        Returns:
            User: Updated user instance
        """
        allowed_fields = {
            "first_name",
            "last_name",
            "phone_number",
            "image",
            "banner_image",
            "email_notifications",
            "sms_notifications",
            "newsletter",
        }
        for attr, value in data.items():
            if attr in allowed_fields:
                setattr(user, attr, value)
        user.save()
        logger.info(f"Profile updated for {user.email}")
        return user

    @staticmethod
    def change_password(user: User, current_password: str, new_password: str) -> User:
        """
        Change a user's password after verifying the current one.

        Args:
            user (User): User instance
            current_password (str): The user's existing password
            new_password (str): The desired new password

        Returns:
            User: Updated user instance

        Raises:
            ValidationError: If current password is wrong or new password is too short
        """
        if not user.check_password(current_password):
            raise ValidationError(
                "Current password is incorrect",
                details={"field": "current_password"},
            )
        if len(new_password) < 8:
            raise ValidationError(
                "New password must be at least 8 characters",
                details={"field": "new_password"},
            )
        user.set_password(new_password)
        user.save(update_fields=["password"])
        logger.info(f"Password changed for {user.email}")
        return user

    @staticmethod
    def get_or_create_profile(user: User):
        """
        Get or create the UserProfile for a user.

        Returns:
            UserProfile: Profile instance
        """
        from accounts.models import UserProfile

        profile, _ = UserProfile.objects.get_or_create(user=user)
        return profile

    @staticmethod
    def update_user_profile(user: User, data: dict):
        """
        Update the UserProfile (bio, website, location, date_of_birth).

        Args:
            user (User): User instance
            data (dict): Profile fields to update

        Returns:
            UserProfile: Updated profile instance
        """
        from accounts.models import UserProfile

        profile, _ = UserProfile.objects.get_or_create(user=user)
        allowed_fields = {"bio", "website", "location", "date_of_birth"}
        for attr, value in data.items():
            if attr in allowed_fields:
                setattr(profile, attr, value)
        profile.save()
        logger.info(f"UserProfile updated for {user.email}")
        return profile

    # ── Admin listing & filtering ─────────────────────────────────────────────

    @staticmethod
    def get_all_users(filters: dict = None) -> QuerySet:
        """
        Get all users with optional filtering.

        Args:
            filters (dict): Optional filters:
                - is_active (bool)
                - is_verified (bool)
                - is_staff (bool)
                - search (str): searches email, first_name, last_name
                - role (str): filter by role name

        Returns:
            QuerySet: Filtered users ordered by date_joined desc
        """
        from django.db.models import Q

        qs = User.objects.select_related("security_profile").prefetch_related(
            "user_roles__role"
        )

        if filters:
            if filters.get("is_active") is not None:
                qs = qs.filter(is_active=filters["is_active"])
            if filters.get("is_verified") is not None:
                qs = qs.filter(is_verified=filters["is_verified"])
            if filters.get("is_staff") is not None:
                qs = qs.filter(is_staff=filters["is_staff"])
            if filters.get("search"):
                q = filters["search"]
                qs = qs.filter(
                    Q(email__icontains=q)
                    | Q(first_name__icontains=q)
                    | Q(last_name__icontains=q)
                )
            if filters.get("role"):
                qs = qs.filter(user_roles__role__name=filters["role"])

        return qs.order_by("-date_joined")

    @staticmethod
    def get_user_count(filters: dict = None) -> int:
        """Return total user count, optionally filtered."""
        return UserService.get_all_users(filters).count()

    # ── Activation management ─────────────────────────────────────────────────

    @staticmethod
    def activate_user(user_id) -> User:
        """
        Activate a user account.

        Args:
            user_id (UUID): User ID

        Returns:
            User: Updated user instance

        Raises:
            User.DoesNotExist: If user not found
        """
        user = User.objects.get(id=user_id)
        user.is_active = True
        user.save(update_fields=["is_active"])
        logger.info(f"User {user.email} activated")
        return user

    @staticmethod
    def deactivate_user(user_id) -> User:
        """
        Deactivate a user account.

        Args:
            user_id (UUID): User ID

        Returns:
            User: Updated user instance

        Raises:
            User.DoesNotExist: If user not found
            ValidationError: If trying to deactivate a superuser
        """
        user = User.objects.get(id=user_id)
        if user.is_superuser:
            raise ValidationError("Cannot deactivate a superuser account")
        user.is_active = False
        user.save(update_fields=["is_active"])
        logger.info(f"User {user.email} deactivated")
        return user

    @staticmethod
    def bulk_activate(user_ids: list) -> int:
        """
        Activate multiple users at once.

        Args:
            user_ids (list): List of user UUIDs

        Returns:
            int: Number of users activated
        """
        count = User.objects.filter(id__in=user_ids).update(is_active=True)
        logger.info(f"Bulk activated {count} users")
        return count

    @staticmethod
    def bulk_deactivate(user_ids: list) -> int:
        """
        Deactivate multiple users at once (skips superusers).

        Args:
            user_ids (list): List of user UUIDs

        Returns:
            int: Number of users deactivated
        """
        count = User.objects.filter(id__in=user_ids, is_superuser=False).update(
            is_active=False
        )
        logger.info(f"Bulk deactivated {count} users")
        return count

    # ── Staff flag management ─────────────────────────────────────────────────

    @staticmethod
    def set_staff_status(user_id, is_staff: bool) -> User:
        """
        Grant or revoke staff (Django admin) access.

        Args:
            user_id (UUID): User ID
            is_staff (bool): New staff status

        Returns:
            User: Updated user instance
        """
        user = User.objects.get(id=user_id)
        user.is_staff = is_staff
        user.save(update_fields=["is_staff"])
        action = "granted" if is_staff else "revoked"
        logger.info(f"Staff access {action} for {user.email}")
        return user

    # ── Role management (delegates to RBACService) ────────────────────────────

    @staticmethod
    def assign_role(user_id, role_name: str, assigned_by=None) -> None:
        """
        Assign a role to a user.

        Args:
            user_id (UUID): Target user ID
            role_name (str): Role name ('admin', 'staff', 'customer')
            assigned_by (User): Admin performing the assignment
        """
        from accounts.services.rbac_service import RBACService

        user = User.objects.get(id=user_id)
        RBACService.assign_role(user, role_name, assigned_by=assigned_by)
        logger.info(f'Role "{role_name}" assigned to {user.email}')

    @staticmethod
    def remove_role(user_id, role_name: str, removed_by=None) -> None:
        """
        Remove a role from a user.

        Args:
            user_id (UUID): Target user ID
            role_name (str): Role name to remove
            removed_by (User): Admin performing the removal
        """
        from accounts.services.rbac_service import RBACService

        user = User.objects.get(id=user_id)
        RBACService.remove_role(user, role_name, removed_by=removed_by)
        logger.info(f'Role "{role_name}" removed from {user.email}')

    @staticmethod
    def get_user_roles(user_id) -> list:
        """
        Get all roles assigned to a user.

        Args:
            user_id (UUID): User ID

        Returns:
            list: Role names
        """
        from accounts.services.rbac_service import RBACService

        user = User.objects.get(id=user_id)
        return list(RBACService.get_user_roles(user).values_list("name", flat=True))

    # ── Security profile management ───────────────────────────────────────────

    @staticmethod
    def unlock_account(user_id) -> User:
        """
        Unlock a locked user account by resetting failed login attempts.

        Args:
            user_id (UUID): User ID

        Returns:
            User: User instance
        """
        from accounts.models import UserSecurityProfile

        user = User.objects.get(id=user_id)
        profile, _ = UserSecurityProfile.objects.get_or_create(user=user)
        profile.reset_failed_attempts()
        logger.info(f"Account unlocked for {user.email}")
        return user

    @staticmethod
    def force_password_reset(user_id) -> str:
        """
        Generate a password reset token for a user (admin-initiated).

        Args:
            user_id (UUID): User ID

        Returns:
            str: Password reset token
        """
        from django.core.cache import cache
        from django.utils.crypto import get_random_string

        user = User.objects.get(id=user_id)
        reset_token = get_random_string(32)
        cache.set(f"reset:{reset_token}", str(user.id), 3600)
        logger.info(f"Admin-initiated password reset token generated for {user.email}")
        return reset_token

    @staticmethod
    def get_user_stats() -> dict:
        """
        Return aggregate user statistics for the admin dashboard.

        Returns:
            dict: total, active, inactive, verified, unverified, staff counts
        """
        total = User.objects.count()
        active = User.objects.filter(is_active=True).count()
        verified = User.objects.filter(is_verified=True).count()
        staff = User.objects.filter(is_staff=True).count()
        return {
            "total": total,
            "active": active,
            "inactive": total - active,
            "verified": verified,
            "unverified": total - verified,
            "staff": staff,
        }
