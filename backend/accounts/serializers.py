"""
Account serializers for TechNova backend.

This module provides serializers for the User model, used for
user profile representation and registration.
"""

from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import Address, UserProfile
from .services import UserService
from core.utils import get_absolute_url

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    """
    Serializer for User model representation.

    Used for reading and updating user profile data.
    Excludes sensitive fields like password.
    """

    class Meta:
        model = User
        fields = (
            "id",
            "email",
            "first_name",
            "last_name",
            "phone_number",
            "mfa_enabled",
            "is_verified",
            "is_staff",
            "is_superuser",
            "image",
            "banner_image",
            "email_notifications",
            "sms_notifications",
            "newsletter",
            "date_joined",
        )
        read_only_fields = (
            "id",
            "is_verified",
            "is_staff",
            "is_superuser",
            "date_joined",
        )

    def to_representation(self, instance):
        """Convert relative image URLs to absolute URLs."""
        data = super().to_representation(instance)
        if instance.image:
            data["image"] = get_absolute_url(instance.image.image.url)
        else:
            data["image"] = None
        if instance.banner_image:
            data["banner_image"] = get_absolute_url(instance.banner_image.image.url)
        else:
            data["banner_image"] = None
        return data


class RegisterSerializer(serializers.ModelSerializer):
    """
    Serializer for user registration.

    Validates email uniqueness and password strength.
    Password is write-only and not included in response output.
    """

    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name")

    def validate_email(self, value):
        """Check if email already exists."""
        if User.objects.filter(email=value).exists():
            raise serializers.ValidationError("A user with this email already exists.")
        return value

    def validate_password(self, value):
        """Validate password strength."""
        if len(value) < 8:
            raise serializers.ValidationError(
                "Password must be at least 8 characters long."
            )
        return value


class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = (
            "id",
            "label",
            "first_name",
            "last_name",
            "address_line1",
            "address_line2",
            "city",
            "state",
            "postal_code",
            "country",
            "phone",
            "is_default",
            "created_at",
        )
        read_only_fields = ("id", "created_at")


class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = UserProfile
        fields = ("bio", "website", "location", "date_of_birth", "updated_at")
        read_only_fields = ("updated_at",)
