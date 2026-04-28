"""
Address management service for TechNova backend.
"""

import logging
from django.contrib.auth import get_user_model
from core.exceptions import ValidationError
from accounts.models import Address

logger = logging.getLogger(__name__)

User = get_user_model()

REQUIRED_FIELDS = (
    "first_name",
    "last_name",
    "address_line1",
    "city",
    "state",
    "postal_code",
)


class AddressService:
    """Service for user address CRUD operations."""

    @staticmethod
    def _validate(data: dict, require_all: bool = True) -> None:
        """
        Validate address data.

        Args:
            data: Address field dict
            require_all: When True (create), all required fields must be present.
                         When False (update), only validate fields that are present.

        Raises:
            ValidationError: If any required field is missing or blank.
        """
        errors = {}
        for field in REQUIRED_FIELDS:
            if require_all:
                value = data.get(field, "")
                if not value or not str(value).strip():
                    errors[field] = f"{field} is required"
            else:
                # Only validate if the field is explicitly being updated
                if field in data and not str(data[field]).strip():
                    errors[field] = f"{field} cannot be blank"

        if errors:
            raise ValidationError("Address validation failed", details=errors)

    @staticmethod
    def get_addresses(user):
        """Return all addresses for a user."""
        return Address.objects.filter(user=user)

    @staticmethod
    def create_address(user, data: dict) -> Address:
        """
        Create a new address for a user.

        Validates required fields. If is_default=True or this is the user's
        first address, it becomes the default.

        Raises:
            ValidationError: If required fields are missing or blank.
        """
        AddressService._validate(data, require_all=True)

        is_default = data.get("is_default", False)
        is_first = not Address.objects.filter(user=user).exists()
        make_default = bool(is_default or is_first)

        if make_default:
            Address.objects.filter(user=user, is_default=True).update(is_default=False)

        address = Address.objects.create(
            user=user,
            label=data.get("label", "Home"),
            first_name=data["first_name"],
            last_name=data["last_name"],
            address_line1=data["address_line1"],
            address_line2=data.get("address_line2", ""),
            city=data["city"],
            state=data["state"],
            postal_code=data["postal_code"],
            country=data.get("country", "United States"),
            phone=data.get("phone", ""),
            is_default=make_default,
        )
        logger.info(f"Address created for {user.email}: {address.id}")
        return address

    @staticmethod
    def get_address(user, address_id) -> Address:
        """
        Retrieve a specific address belonging to a user.

        Raises:
            ValidationError: If address not found or doesn't belong to user.
        """
        try:
            return Address.objects.get(pk=address_id, user=user)
        except Address.DoesNotExist:
            raise ValidationError("Address not found", details={"id": str(address_id)})

    @staticmethod
    def update_address(user, address_id, data: dict) -> Address:
        """
        Update an existing address.

        Validates any fields being updated. If is_default is set to True,
        clears other defaults first.

        Raises:
            ValidationError: If any updated required field is blank.
        """
        AddressService._validate(data, require_all=False)

        address = AddressService.get_address(user, address_id)

        if data.get("is_default"):
            Address.objects.filter(user=user, is_default=True).update(is_default=False)

        allowed_fields = {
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
        }
        for attr, value in data.items():
            if attr in allowed_fields:
                setattr(address, attr, value)

        address.save()
        logger.info(f"Address {address.id} updated for {user.email}")
        return address

    @staticmethod
    def delete_address(user, address_id) -> None:
        """Delete an address belonging to a user."""
        address = AddressService.get_address(user, address_id)
        address.delete()
        logger.info(f"Address {address_id} deleted for {user.email}")

    @staticmethod
    def set_default(user, address_id) -> Address:
        """Set an address as the user's default."""
        address = AddressService.get_address(user, address_id)
        Address.objects.filter(user=user, is_default=True).update(is_default=False)
        address.is_default = True
        address.save(update_fields=["is_default"])
        logger.info(f"Address {address.id} set as default for {user.email}")
        return address
