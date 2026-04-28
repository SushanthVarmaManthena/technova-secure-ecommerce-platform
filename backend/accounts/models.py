"""
User account models for TechNova e-commerce platform.

This module defines the User model, UserManager, and security-related models
for authentication, MFA, device tracking, and role-based access control.
"""

import uuid
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.db import models
from django.utils import timezone
from media_library.models import MediaImage


class UserManager(BaseUserManager):
    """
    Custom manager for User model using email as the unique identifier.

    Provides methods to create regular users and superusers without
    a username field.
    """

    def create_user(self, email, password=None, **extra_fields):
        """
        Create and save a regular user with the given email and password.

        Args:
            email (str): User email address (required)
            password (str): User password (optional)
            **extra_fields: Additional fields to set on the user model

        Returns:
            User: Created user instance

        Raises:
            ValueError: If email is not provided
        """
        if not email:
            raise ValueError("The Email field must be set")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        """
        Create and save a superuser with the given email and password.

        Args:
            email (str): Superuser email address
            password (str): Superuser password
            **extra_fields: Additional fields; is_staff and is_superuser default to True

        Returns:
            User: Created superuser instance
        """
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("is_verified", True)
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User model for TechNova using email as the primary identifier.

    Replaces the default Django username-based auth with email-based auth.
    Includes profile information, MFA settings, and audit timestamps.

    Attributes:
        id (UUID): Unique user identifier
        email (str): Email address used as username
        first_name (str): User's first name
        last_name (str): User's last name
        phone_number (str): Optional phone number
        image (ForeignKey): Profile avatar image
        banner_image (ForeignKey): Profile banner image
        mfa_enabled (bool): Whether MFA is enabled for this account
        mfa_secret (str): TOTP secret for MFA
        is_verified (bool): Whether email has been verified
        date_joined (DateTime): Account creation timestamp
        last_login (DateTime): Last login timestamp
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    username = None
    email = models.EmailField("email address", unique=True, db_index=True)

    # Profile information
    first_name = models.CharField(max_length=150, blank=True)
    last_name = models.CharField(max_length=150, blank=True)
    phone_number = models.CharField(max_length=15, blank=True, null=True)
    image = models.ForeignKey(
        MediaImage,
        related_name="user_avatars",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )
    banner_image = models.ForeignKey(
        MediaImage,
        related_name="user_banners",
        on_delete=models.SET_NULL,
        blank=True,
        null=True,
    )

    # MFA & Security
    mfa_enabled = models.BooleanField(default=False)
    mfa_secret = models.CharField(max_length=256, blank=True, null=True)
    mfa_method = models.CharField(
        max_length=20,
        choices=[("app", "Authenticator App"), ("email", "Email")],
        default="app",
        blank=True,
    )
    is_verified = models.BooleanField(default=False)

    # Notification preferences
    email_notifications = models.BooleanField(default=True)
    sms_notifications = models.BooleanField(default=False)
    newsletter = models.BooleanField(default=True)

    # Audit
    date_joined = models.DateTimeField(auto_now_add=True)
    last_login = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    objects = UserManager()

    class Meta:
        indexes = [
            models.Index(fields=["email"]),
            models.Index(fields=["is_verified"]),
        ]

    def __str__(self):
        return self.email


class UserSecurityProfile(models.Model):
    """
    Security profile for user accounts.

    Stores security-related information separate from the main User model
    to keep the User model clean and focused.
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="security_profile",
        primary_key=True,
    )

    # Login security
    failed_login_attempts = models.IntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    last_password_change = models.DateTimeField(auto_now_add=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["locked_until"]),
        ]

    def __str__(self):
        return f"Security Profile for {self.user.email}"

    def is_locked(self):
        """
        Check if account is currently locked.

        Returns:
            bool: True if account is locked, False otherwise
        """
        if self.locked_until and self.locked_until > timezone.now():
            return True
        return False

    def reset_failed_attempts(self):
        """Reset failed login attempts counter and unlock account."""
        self.failed_login_attempts = 0
        self.locked_until = None
        self.save(update_fields=["failed_login_attempts", "locked_until"])

    def increment_failed_attempts(
        self, lockout_threshold=5, lockout_duration_minutes=30
    ):
        """
        Increment failed login attempts and lock account if threshold exceeded.

        Args:
            lockout_threshold: Number of failed attempts before lockout
            lockout_duration_minutes: Duration of lockout in minutes
        """
        self.failed_login_attempts += 1

        if self.failed_login_attempts >= lockout_threshold:
            from datetime import timedelta

            self.locked_until = timezone.now() + timedelta(
                minutes=lockout_duration_minutes
            )

        self.save(update_fields=["failed_login_attempts", "locked_until"])


class UserDevice(models.Model):
    """
    Tracks devices used by users for risk-based authentication.

    Stores device fingerprints to detect logins from new devices.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="devices")

    # Device information
    device_hash = models.CharField(max_length=64, db_index=True)
    user_agent = models.TextField()
    device_name = models.CharField(max_length=255, blank=True)

    # Location
    last_ip_address = models.GenericIPAddressField()
    last_location = models.CharField(max_length=100, blank=True)  # Country code

    # Status
    is_trusted = models.BooleanField(default=False)
    first_seen = models.DateTimeField(auto_now_add=True)
    last_seen = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "device_hash"]),
            models.Index(fields=["device_hash"]),
        ]
        unique_together = [["user", "device_hash"]]

    def __str__(self):
        return f"{self.user.email} - {self.device_name or 'Unknown Device'}"


class MFABackupCode(models.Model):
    """
    Backup codes for MFA recovery.

    Stores hashed backup codes that can be used when TOTP is unavailable.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="backup_codes"
    )

    code_hash = models.CharField(max_length=128)
    is_used = models.BooleanField(default=False)
    used_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["user", "is_used"]),
        ]

    def __str__(self):
        status = "Used" if self.is_used else "Available"
        return f"Backup Code for {self.user.email} - {status}"

    def mark_as_used(self):
        """Mark this backup code as used."""
        self.is_used = True
        self.used_at = timezone.now()
        self.save(update_fields=["is_used", "used_at"])


class Role(models.Model):
    """
    Role model for RBAC system.

    Defines roles that can be assigned to users with associated permissions.
    """

    ADMIN = "admin"
    STAFF = "staff"
    CUSTOMER = "customer"

    ROLE_CHOICES = [
        (ADMIN, "Administrator"),
        (STAFF, "Staff"),
        (CUSTOMER, "Customer"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=50, unique=True, choices=ROLE_CHOICES)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return self.get_name_display()


class Permission(models.Model):
    """
    Permission model for RBAC system.

    Defines granular permissions that can be assigned to roles.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100, unique=True)
    codename = models.CharField(max_length=100, unique=True, db_index=True)
    description = models.TextField(blank=True)
    resource = models.CharField(max_length=50)  # e.g., 'order', 'product', 'user'
    action = models.CharField(
        max_length=50
    )  # e.g., 'create', 'read', 'update', 'delete'
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [
            models.Index(fields=["codename"]),
            models.Index(fields=["resource", "action"]),
        ]
        unique_together = [["resource", "action"]]

    def __str__(self):
        return f"{self.name} ({self.codename})"


class RolePermission(models.Model):
    """
    Many-to-many relationship between roles and permissions.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    role = models.ForeignKey(
        Role, on_delete=models.CASCADE, related_name="role_permissions"
    )
    permission = models.ForeignKey(
        Permission, on_delete=models.CASCADE, related_name="role_permissions"
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["role", "permission"]]
        indexes = [
            models.Index(fields=["role", "permission"]),
        ]

    def __str__(self):
        return f"{self.role.name} - {self.permission.codename}"


class UserRole(models.Model):
    """
    Assigns roles to users.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="user_roles")
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name="user_roles")
    assigned_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="assigned_roles"
    )
    assigned_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = [["user", "role"]]
        indexes = [
            models.Index(fields=["user", "role"]),
        ]

    def __str__(self):
        return f"{self.user.email} - {self.role.name}"


class UserProfile(models.Model):
    """
    Extended profile data for a user (OneToOne with User).

    Stores bio, social links, and display preferences separate from
    the core User model to keep it lean.
    """

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        related_name="profile",
        primary_key=True,
    )

    bio = models.TextField(blank=True, default="")
    website = models.URLField(blank=True, default="")
    location = models.CharField(max_length=150, blank=True, default="")
    date_of_birth = models.DateField(null=True, blank=True)

    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        indexes = [
            models.Index(fields=["user"]),
        ]

    def __str__(self):
        return f"Profile for {self.user.email}"


class Address(models.Model):
    """
    Saved shipping/billing address for a user.
    """

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="addresses")
    label = models.CharField(max_length=100, blank=True, default="Home")
    first_name = models.CharField(max_length=150)
    last_name = models.CharField(max_length=150)
    address_line1 = models.CharField(max_length=255)
    address_line2 = models.CharField(max_length=255, blank=True, default="")
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)
    country = models.CharField(max_length=100, default="United States")
    phone = models.CharField(max_length=20, blank=True, default="")
    is_default = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-is_default", "-created_at"]
        indexes = [
            models.Index(fields=["user", "is_default"]),
        ]

    def __str__(self):
        return f"{self.user.email} – {self.label or self.address_line1}"
