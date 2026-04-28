"""
Cart service for TechNova e-commerce platform.

This module provides business logic for shopping cart management
including item creation, retrieval, addition, and removal.
"""

import logging
from core.exceptions import NotFoundError
from ..models import CartItem
from catalog.models import Product

logger = logging.getLogger(__name__)


class CartService:
    """
    Service for managing user shopping carts.

    Provides methods for creating cart items, retrieving a user's cart,
    adding products with quantity management, and removing items.
    """

    @staticmethod
    def create_item(data):
        """
        Create a new cart item directly from data dict.

        Args:
            data (dict): Cart item data containing user, product, quantity,
                         color, and size fields

        Returns:
            CartItem: Created cart item instance
        """
        logger.info(
            f"Creating cart item for user {data.get('user')} and product {data.get('product')}"
        )
        return CartItem.objects.create(
            user=data["user"],
            product=data["product"],
            quantity=data.get("quantity", 1),
            color=data.get("color"),
            size=data.get("size"),
        )

    @staticmethod
    def get_user_cart(user):
        """
        Retrieve all cart items for a user.

        Args:
            user (User): User instance

        Returns:
            QuerySet: Cart items with related product data prefetched
        """
        logger.debug(f"Fetching cart for user {user.id}")
        return CartItem.objects.filter(user=user).select_related("product")

    @staticmethod
    def add_to_cart(user, product_id, quantity, color="", size=""):
        """
        Add a product to the user's cart or increment quantity if already present.

        If a cart item with the same user, product, color, and size already exists,
        the quantity is incremented. Otherwise, a new cart item is created.

        Args:
            user (User): User adding the product
            product_id (UUID): ID of the product to add
            quantity (int): Number of units to add
            color (str): Selected color variant (default: '')
            size (str): Selected size variant (default: '')

        Returns:
            CartItem: Created or updated cart item instance

        Raises:
            Product.DoesNotExist: If the product is not found
        """
        logger.info(
            f"Adding product {product_id} to cart for user {user.id}, quantity: {quantity}"
        )
        try:
            product = Product.objects.get(id=product_id)
        except Product.DoesNotExist:
            raise NotFoundError(
                message="Product not found", details={"product_id": product_id}
            )
        cart_item, created = CartItem.objects.get_or_create(
            user=user,
            product=product,
            color=color,
            size=size,
            defaults={"quantity": quantity},
        )
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
            logger.info(
                f"Updated cart item {cart_item.id}, new quantity: {cart_item.quantity}"
            )
        else:
            logger.info(f"Created new cart item {cart_item.id}")

        try:
            from notifications.services.notification_service import NotificationService

            NotificationService.create_notification(
                user=user,
                title="Item Added to Cart",
                message=f'"{product.title}" has been added to your cart.',
                notification_type="product",
            )
        except Exception as e:
            logger.warning(f"Could not send cart notification: {e}")

        return cart_item

    @staticmethod
    def remove_from_cart(user, item_id):
        """
        Remove a specific cart item for a user.

        Args:
            user (User): User who owns the cart item
            item_id (UUID): ID of the cart item to remove

        Returns:
            tuple: (number_deleted, dict_of_deleted_types)
        """
        logger.info(f"Removing cart item {item_id} for user {user.id}")
        result = CartItem.objects.filter(user=user, id=item_id).delete()
        logger.info(f"Removed {result[0]} cart item(s)")

        if result[0]:
            try:
                from notifications.services.notification_service import (
                    NotificationService,
                )

                NotificationService.create_notification(
                    user=user,
                    title="Item Removed from Cart",
                    message="An item has been removed from your cart.",
                    notification_type="product",
                )
            except Exception as e:
                logger.warning(f"Could not send cart remove notification: {e}")

        return result

    @staticmethod
    def clear_cart(user):
        """
        Clear all items from user's cart.

        Args:
            user (User): User whose cart to clear

        Returns:
            int: Number of items deleted
        """
        logger.info(f"Clearing cart for user {user.id}")
        result = CartItem.objects.filter(user=user).delete()
        logger.info(f"Cleared {result[0]} cart item(s)")
        return result[0]

    @staticmethod
    def sync_cart(user, items):
        """
        Sync local cart items with user's cart.

        Adds items from localStorage to user's cart. If item already exists,
        increments quantity.

        Args:
            user (User): User instance
            items (list): List of items from localStorage
                         [{'product_id': uuid, 'quantity': int, 'color': str, 'size': str}, ...]

        Returns:
            dict: {'added': count, 'updated': count}
        """
        logger.info(f"Syncing {len(items)} cart items for user {user.id}")
        added = 0
        updated = 0

        for item in items:
            try:
                product_id = item.get("product_id")
                quantity = item.get("quantity", 1)
                color = item.get("color", "")
                size = item.get("size", "")

                if product_id:
                    CartService.add_to_cart(user, product_id, quantity, color, size)
                    added += 1
            except Product.DoesNotExist:
                logger.warning(f"Product {item.get('product_id')} not found, skipping")
                continue

        logger.info(
            f"Cart sync completed for user {user.id}: added {added}, updated {updated}"
        )
        return {"added": added, "updated": updated}
