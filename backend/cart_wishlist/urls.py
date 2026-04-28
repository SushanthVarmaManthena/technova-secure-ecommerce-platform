from django.urls import path
from .views import (
    CartListView, 
    CartAddItemView, 
    CartRemoveItemView, 
    CartClearView,
    WishlistListView, 
    WishlistToggleItemView,
    CartItemCreateView,
    WishlistItemCreateView,
    SyncCartWishlistView,
)

urlpatterns = [
    path('cart/', CartListView.as_view(), name='cart_list'),
    path('cart/add/', CartAddItemView.as_view(), name='cart_add'),
    path('cart/remove/<uuid:pk>/', CartRemoveItemView.as_view(), name='cart_remove'),
    path('cart/clear/', CartClearView.as_view(), name='cart_clear'),
    path('wishlist/', WishlistListView.as_view(), name='wishlist_list'),
    path('wishlist/toggle/', WishlistToggleItemView.as_view(), name='wishlist_toggle'),
    path('sync/', SyncCartWishlistView.as_view(), name='sync_cart_wishlist'),
    path('admin/cart/create/', CartItemCreateView.as_view(), name='cart_item_create'),
    path('admin/wishlist/create/', WishlistItemCreateView.as_view(), name='wishlist_item_create'),
]
