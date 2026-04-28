"""
Cart and wishlist API views for TechNova e-commerce platform.

This module provides API endpoints for managing user shopping carts
and wishlists, including adding, removing, and toggling items.
"""

from django.shortcuts import get_object_or_404
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import CartItemSerializer, WishlistItemSerializer
from .services import CartService, WishlistService
from catalog.models import Product


class CartListView(generics.ListAPIView):
    """
    List all cart items for the authenticated user.

    GET /api/v1/cart/
    Requires authentication.
    """

    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return cart items for the current user."""
        return CartService.get_user_cart(self.request.user)


class CartAddItemView(generics.CreateAPIView):
    """
    Add a product to the authenticated user's cart.

    POST /api/v1/cart/add/
    {
        "product_id": "<uuid>",
        "quantity": 1,
        "color": "red",
        "size": "M"
    }
    Requires authentication.
    """

    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """Add or increment a cart item."""
        product_id = request.data.get("product_id")
        quantity = int(request.data.get("quantity", 1))
        color = request.data.get("color", "")
        size = request.data.get("size", "")

        try:
            item = CartService.add_to_cart(
                request.user, product_id, quantity, color, size
            )
            serializer = self.get_serializer(item)
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CartRemoveItemView(generics.DestroyAPIView):
    """
    Remove a specific cart item for the authenticated user.

    DELETE /api/v1/cart/<id>/
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]

    def perform_destroy(self, instance):
        """Remove the cart item via CartService."""
        CartService.remove_from_cart(self.request.user, instance.id)

    def get_queryset(self):
        """Return cart items for the current user."""
        return CartService.get_user_cart(self.request.user)


class WishlistListView(generics.ListAPIView):
    """
    List all wishlist items for the authenticated user.

    GET /api/v1/wishlist/
    Requires authentication.
    """

    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Return wishlist items for the current user."""
        return WishlistService.get_user_wishlist(self.request.user)


class WishlistToggleItemView(generics.GenericAPIView):
    """
    Toggle a product in the authenticated user's wishlist.

    Adds the product if not present, removes it if already in the wishlist.

    POST /api/v1/wishlist/toggle/
    {
        "product_id": "<uuid>"
    }
    Requires authentication. Returns the updated wishlist and action taken.
    """

    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        """Toggle a product in / out of the wishlist."""
        product_id = request.data.get("product_id")
        try:
            added, action = WishlistService.toggle_wishlist(request.user, product_id)
            items = WishlistService.get_user_wishlist(request.user)
            return Response(
                {
                    "action": action,
                    "items": WishlistItemSerializer(items, many=True).data,
                },
                status=status.HTTP_200_OK if not added else status.HTTP_201_CREATED,
            )
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)


class CartItemCreateView(generics.CreateAPIView):
    """
    Admin endpoint to directly create a cart item.

    POST /api/v1/cart/admin/create/
    Requires admin authentication.
    """

    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a cart item directly via CartService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        product_id = data.pop("product_id", None)
        if not data.get("product") and product_id:
            data["product"] = get_object_or_404(Product, id=product_id)
        item = CartService.create_item(data)
        output = self.get_serializer(item)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class WishlistItemCreateView(generics.CreateAPIView):
    """
    Admin endpoint to directly create a wishlist item.

    POST /api/v1/wishlist/admin/create/
    Requires admin authentication.
    """

    serializer_class = WishlistItemSerializer
    permission_classes = [permissions.IsAdminUser]

    def create(self, request, *args, **kwargs):
        """Create a wishlist item directly via WishlistService."""
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data.copy()
        product_id = data.pop("product_id", None)
        if not data.get("product") and product_id:
            data["product"] = get_object_or_404(Product, id=product_id)
        item = WishlistService.create_item(data)
        output = self.get_serializer(item)
        headers = self.get_success_headers(output.data)
        return Response(output.data, status=status.HTTP_201_CREATED, headers=headers)


class SyncCartWishlistView(generics.GenericAPIView):
    """
    Sync local cart and wishlist items to user's account.

    POST /api/v1/sync/
    {
        "cart": [
            {"product_id": "uuid", "quantity": 1, "color": "red", "size": "M"}
        ],
        "wishlist": [
            {"product_id": "uuid"}
        ]
    }
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]
    serializer_class = CartItemSerializer

    def post(self, request):
        """Sync local storage items to user's account."""
        cart_items = request.data.get("cart", [])
        wishlist_items = request.data.get("wishlist", [])

        # Sync cart items
        cart_result = CartService.sync_cart(request.user, cart_items)

        # Sync wishlist items
        wishlist_result = WishlistService.sync_wishlist(request.user, wishlist_items)

        # Get updated cart and wishlist
        cart = CartService.get_user_cart(request.user)
        wishlist = WishlistService.get_user_wishlist(request.user)

        return Response(
            {
                "cart": CartItemSerializer(cart, many=True).data,
                "wishlist": WishlistItemSerializer(wishlist, many=True).data,
                "sync_result": {
                    "cart_added": cart_result["added"],
                    "wishlist_added": wishlist_result["added"],
                },
            },
            status=status.HTTP_200_OK,
        )


class CartClearView(APIView):
    """
    Clear all cart items for the authenticated user.

    DELETE /api/v1/cart-wishlist/cart/clear/
    Requires authentication.
    """

    permission_classes = [permissions.IsAuthenticated]

    def delete(self, request):
        """Clear all cart items."""
        count = CartService.clear_cart(request.user)
        return Response(
            {"message": f"Cleared {count} cart item(s)", "deleted": count},
            status=status.HTTP_200_OK,
        )
