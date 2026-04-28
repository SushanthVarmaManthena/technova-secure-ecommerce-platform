import { useEffect, useCallback, useRef } from "react";
import { useAppDispatch } from "@/redux/hooks";
import { fetchCart, syncCartSuccess, syncCartFailure } from "@/redux/features/cart-slice";
import { setWishlistItems } from "@/redux/features/wishlist-slice";
import apiClient from "@/lib/api-client";
import { getLocalCart, clearLocalCart, getLocalWishlist, clearLocalWishlist } from "@/lib/localStorage";
import toast from "react-hot-toast";

const MAX_SYNC_RETRIES = 3;
const SYNC_RETRY_DELAY = 1000;

interface SyncResult {
  cart: any[];
  wishlist: any[];
  synced: boolean;
}

const normalizeCartItems = (items: any[]) =>
  items
    .map((item) => ({
      product_id: item.product_id || item.productId || "",
      quantity: Number(item.quantity || 1),
      color: item.color || "",
      size: item.size || "",
    }))
    .filter((item) => Boolean(item.product_id));

const normalizeWishlistItems = (items: any[]) =>
  items
    .map((item) => ({
      product_id: item.product_id || item.productId || "",
    }))
    .filter((item) => Boolean(item.product_id));

const performSync = async (cartItems: any[], wishlistItems: any[]): Promise<SyncResult> => {
  const response = await apiClient.post("/cart-wishlist/sync/", {
    cart: normalizeCartItems(cartItems),
    wishlist: normalizeWishlistItems(wishlistItems),
  });
  
  return {
    cart: response.data.cart || [],
    wishlist: response.data.wishlist || [],
    synced: true,
  };
};

export const useCartWishlistSync = () => {
  const dispatch = useAppDispatch();
  const syncInProgress = useRef(false);
  const retryCount = useRef(0);
  const isAuthenticated = useRef(false);

  const checkAuth = useCallback(async (): Promise<boolean> => {
    try {
      await apiClient.get("/accounts/me/");
      return true;
    } catch {
      return false;
    }
  }, []);

  const syncWithRetry = useCallback(async (
    cartItems: any[],
    wishlistItems: any[],
    isAuth: boolean,
    retry: number = 0
  ): Promise<SyncResult> => {
    if (!isAuth || syncInProgress.current) {
      return { cart: [], wishlist: [], synced: false };
    }

    try {
      syncInProgress.current = true;
      const result = await performSync(cartItems, wishlistItems);
      return result;
    } catch (error) {
      console.error(`Sync attempt ${retry + 1} failed:`, error);
      
      if (retry < MAX_SYNC_RETRIES - 1) {
        await new Promise(resolve => setTimeout(resolve, SYNC_RETRY_DELAY * (retry + 1)));
        return syncWithRetry(cartItems, wishlistItems, isAuth, retry + 1);
      }
      
      return { cart: [], wishlist: [], synced: false };
    } finally {
      syncInProgress.current = false;
    }
  }, []);

  const syncLocalData = useCallback(async (showNotifications: boolean = true): Promise<SyncResult> => {
    const localCart = getLocalCart();
    const localWishlist = getLocalWishlist();

    if (localCart.length === 0 && localWishlist.length === 0) {
      return { cart: [], wishlist: [], synced: false };
    }

    const isAuth = await checkAuth();
    if (!isAuth) {
      return { cart: [], wishlist: [], synced: false };
    }

    const result = await syncWithRetry(localCart, localWishlist, isAuth);
    
    if (result.synced) {
      clearLocalCart();
      clearLocalWishlist();
      if (showNotifications) {
        toast.success("Cart & wishlist synced successfully!");
      }
    } else if (showNotifications) {
      toast.error("Failed to sync cart & wishlist. Please try again.");
    }

    return result;
  }, [checkAuth, syncWithRetry]);

  const handleSyncComplete = useCallback(async (result: SyncResult) => {
    if (result.synced && result.cart.length > 0) {
      dispatch(syncCartSuccess(result.cart));
      dispatch(setWishlistItems(result.wishlist));
    } else {
      dispatch(fetchCart());
    }
  }, [dispatch]);

  useEffect(() => {
    const initSync = async () => {
      const isAuth = await checkAuth();
      isAuthenticated.current = isAuth;
    };
    initSync();
  }, [checkAuth]);

  const onLogin = useCallback(async (): Promise<SyncResult> => {
    isAuthenticated.current = true;
    const localCart = getLocalCart();
    const localWishlist = getLocalWishlist();

    if (localCart.length === 0 && localWishlist.length === 0) {
      return { cart: [], wishlist: [], synced: false };
    }

    if (!isAuthenticated.current) {
      return { cart: [], wishlist: [], synced: false };
    }

    const result = await syncWithRetry(localCart, localWishlist, true);
    
    if (result.synced) {
      clearLocalCart();
      clearLocalWishlist();
      dispatch(syncCartSuccess(result.cart));
      dispatch(setWishlistItems(result.wishlist));
    } else {
      dispatch(syncCartFailure("Sync failed"));
    }

    return result;
  }, [dispatch, syncWithRetry]);

  const onLogout = useCallback(async () => {
    isAuthenticated.current = false;
    dispatch(fetchCart());
  }, [dispatch]);

  return {
    syncLocalData,
    onLogin,
    onLogout,
  };
};