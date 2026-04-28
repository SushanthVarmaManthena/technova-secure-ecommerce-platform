"""
Wishlist service for TechNova e-commerce platform.

This module provides business logic for wishlist management including
item creation, retrieval, and toggle operations.
"""

import logging
from core.exceptions import NotFoundError
from ..models import WishlistItem
from catalog.models import Product

logger = logging.getLogger(__name__)


class WishlistService:
    """
    Service for managing user wishlists.

    Provides methods for creating wishlist items, retrieving a user's
    wishlist, and toggling products in and out of the wishlist.
    """

    @staticmethod
    def create_item(data):
        """
        Create a new wishlist item directly from data dict.

        Args:
            data (dict): Wishlist item data containing user and product fields

        Returns:
            WishlistItem: Created wishlist item instance
        """
        logger.info(
            f"Creating wishlist item for user {data.get('user')} and product {data.get('product')}"
        )
        return WishlistItem.objects.create(
            user=data["user"],
            product=data["product"],
        )

    @staticmethod
    def get_user_wishlist(user):
        """
        Retrieve all wishlist items for a user.

        Args:
            user (User): User instance

        Returns:
            QuerySet: Wishlist items with related product data prefetched
        """
        logger.debug(f"Fetching wishlist for user {user.id}")
        return WishlistItem.objects.filter(user=user).select_related("product")

    @staticmethod
    def toggle_wishlist(user, product_id):
        """
        Toggle a product in the user's wishlist.

        If the product is already in the wishlist, it is removed.
        If it is not present, it is added.

        Args:
            user (User): User instance
            product_id (UUID): ID of the product to toggle

        Returns:
            tuple: (bool, str) - (True/'added' if created, False/'removed' if deleted)

        Raises:
            Product.DoesNotExist: If the product is not found
        """
        logger.info(f"Toggling wishlist for user {user.id}, product {product_id}")
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(
                message="Product not found", details={"product_id": product_id}
            )
        item, created = WishlistItem.objects.get_or_create(user=user, product=product)
        if not created:
            item.delete()
            logger.info(
                f"Removed product {product_id} from wishlist for user {user.id}"
            )
            try:
                from notifications.services.notification_service import (
                    NotificationService,
                )

                NotificationService.create_notification(
                    user=user,
                    title="Removed from Wishlist",
                    message=f'"{product.title}" has been removed from your wishlist.',
                    notification_type="product",
                )
            except Exception as e:
                logger.warning(f"Could not send wishlist notification: {e}")
            return False, "removed"
        logger.info(f"Added product {product_id} to wishlist for user {user.id}")
        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Added to Wishlist",
                message=f'"{product.title}" has been added to your wishlist.',
                notification_type="product",
            )
        except Exception as e:
            logger.warning(f"Could not send wishlist notification: {e}")
        return True, "added"

    @staticmethod
    def sync_wishlist(user, items):
        """
        Sync local wishlist items with user's wishlist.

        Adds items from localStorage to user's wishlist.

        Args:
            user (User): User instance
            items (list): List of items from localStorage
                         [{'product_id': uuid}, ...]

        Returns:
            dict: {'added': count}
        """
        logger.info(f"Syncing {len(items)} wishlist items for user {user.id}")
        added = 0

        for item in items:
            try:
                product_id = item.get("product_id")

                if product_id:
                    product = Product.objects.get(id=product_id)
                    WishlistItem.objects.get_or_create(user=user, product=product)
                    added += 1
            except Product.DoesNotExist:
                logger.warning(f"Product {item.get('product_id')} not found, skipping")
                continue

        logger.info(f"Wishlist sync completed for user {user.id}: added {added}")
        return {"added": added}
