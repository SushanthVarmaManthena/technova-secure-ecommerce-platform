"""
Coupon service for TechNova e-commerce platform.

This module provides business logic for coupon management including
validation, redemption, and discount calculations.
"""

import logging
from decimal import Decimal
from typing import Dict, Optional

from ..models import Coupon

logger = logging.getLogger(__name__)


class CouponService:
    """Service class for coupon-related operations."""

    @staticmethod
    def validate_coupon(code: str, order_amount: Decimal) -> Dict:
        """
        Validate a coupon code and calculate discount.

        Args:
            code: Coupon code string
            order_amount: Order total amount

        Returns:
            Dictionary with validation result and discount info
        """
        try:
            coupon = Coupon.objects.get(code=code.upper())
        except Coupon.DoesNotExist:
            return {"valid": False, "error": "Invalid coupon code", "discount": 0}

        if not coupon.is_valid():
            if not coupon.is_active:
                return {"valid": False, "error": "Coupon is not active", "discount": 0}
            if coupon.times_redeemed >= coupon.max_redemptions:
                return {
                    "valid": False,
                    "error": "Coupon usage limit reached",
                    "discount": 0,
                }
            if coupon.expires_at:
                return {"valid": False, "error": "Coupon has expired", "discount": 0}

        if not coupon.can_be_used_for_order(order_amount):
            return {
                "valid": False,
                "error": f"Minimum order amount of ${coupon.min_order_amount} required",
                "discount": 0,
            }

        discount = float(coupon.calculate_discount(order_amount))

        return {
            "valid": True,
            "coupon": {
                "code": coupon.code,
                "name": coupon.name,
                "discount_type": coupon.discount_type,
                "discount_value": float(coupon.discount_value),
            },
            "discount": discount,
            "message": f"Coupon applied! You save ${discount:.2f}",
        }

    @staticmethod
    def get_all_coupons() -> list:
        """Get all coupons."""
        return list(Coupon.objects.all())

    @staticmethod
    def get_active_coupons() -> list:
        """Get all active coupons."""
        return list(Coupon.objects.filter(is_active=True))

    @staticmethod
    def create_coupon(data: Dict) -> Coupon:
        """
        Create a new coupon.

        Args:
            data: Dictionary with coupon data

        Returns:
            Created Coupon object
        """
        coupon = Coupon.objects.create(
            code=data.get("code", "").upper(),
            name=data.get("name"),
            discount_type=data.get("discount_type", "percentage"),
            discount_value=data.get("discount_value"),
            max_redemptions=data.get("max_redemptions", 100),
            min_order_amount=data.get("min_order_amount", 0),
            expires_at=data.get("expires_at"),
            is_active=data.get("is_active", True),
        )
        logger.info(f"Coupon created: {coupon.code}")
        return coupon

    @staticmethod
    def update_coupon(coupon_id: str, data: Dict) -> Optional[Coupon]:
        """
        Update an existing coupon.

        Args:
            coupon_id: Coupon UUID as string
            data: Dictionary with updated data

        Returns:
            Updated Coupon object or None
        """
        try:
            coupon = Coupon.objects.get(id=coupon_id)

            for key, value in data.items():
                if hasattr(coupon, key):
                    setattr(coupon, key, value)

            coupon.save()
            logger.info(f"Coupon updated: {coupon.code}")
            return coupon
        except Coupon.DoesNotExist:
            logger.error(f"Coupon not found: {coupon_id}")
            return None

    @staticmethod
    def delete_coupon(coupon_id: str) -> bool:
        """
        Delete a coupon.

        Args:
            coupon_id: Coupon UUID as string

        Returns:
            True if deleted, False otherwise
        """
        try:
            coupon = Coupon.objects.get(id=coupon_id)
            code = coupon.code
            coupon.delete()
            logger.info(f"Coupon deleted: {code}")
            return True
        except Coupon.DoesNotExist:
            logger.error(f"Coupon not found: {coupon_id}")
            return False

    @staticmethod
    def toggle_coupon_status(coupon_id: str) -> Optional[Coupon]:
        """
        Toggle coupon active status.

        Args:
            coupon_id: Coupon UUID as string

        Returns:
            Updated Coupon object or None
        """
        try:
            coupon = Coupon.objects.get(id=coupon_id)
            coupon.is_active = not coupon.is_active
            coupon.save()
            logger.info(f"Coupon {coupon.code} status: {coupon.is_active}")
            return coupon
        except Coupon.DoesNotExist:
            logger.error(f"Coupon not found: {coupon_id}")
            return None
