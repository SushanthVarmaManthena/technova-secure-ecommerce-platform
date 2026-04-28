import apiClient from "@/lib/api-client";
import { getLocalStorageData, clearLocalCart, clearLocalWishlist } from "@/lib/localStorage";

type RawCartItem = {
  productId?: string;
  product_id?: string;
  quantity?: number;
  color?: string;
  size?: string;
};

type RawWishlistItem = {
  productId?: string;
  product_id?: string;
};

const normalizeCartItems = (items: RawCartItem[]) =>
  items
    .map((item) => ({
      product_id: item.product_id || item.productId || "",
      quantity: Number(item.quantity || 1),
      color: item.color || "",
      size: item.size || "",
    }))
    .filter((item) => Boolean(item.product_id));

const normalizeWishlistItems = (items: RawWishlistItem[]) =>
  items
    .map((item) => ({
      product_id: item.product_id || item.productId || "",
    }))
    .filter((item) => Boolean(item.product_id));

/**
 * Sync local storage cart and wishlist with user's account after login
 */
export const syncLocalStorageData = async (): Promise<{
  cart: any[];
  wishlist: any[];
  synced: boolean;
}> => {
  try {
    const localData = getLocalStorageData();
    const cartPayload = normalizeCartItems(localData.cart || []);
    const wishlistPayload = normalizeWishlistItems(localData.wishlist || []);
    
    // Only sync if there's data to sync
    if (cartPayload.length === 0 && wishlistPayload.length === 0) {
      return { cart: [], wishlist: [], synced: false };
    }
    
    const response = await apiClient.post("/cart-wishlist/sync/", {
      cart: cartPayload,
      wishlist: wishlistPayload,
    });
    
    // Clear local storage after successful sync
    clearLocalCart();
    clearLocalWishlist();
    
    return {
      cart: response.data.cart || [],
      wishlist: response.data.wishlist || [],
      synced: true,
    };
  } catch (error) {
    console.error("Error syncing local storage data:", error);
    // Return empty on error - user will need to try again or items are lost
    return { cart: [], wishlist: [], synced: false };
  }
};
