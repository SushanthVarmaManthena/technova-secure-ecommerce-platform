"use client";
import { useEffect } from "react";
import { useDispatch } from "react-redux";
import { setWishlistItems } from "@/redux/features/wishlist-slice";
import { getLocalWishlist } from "@/lib/localStorage";
import { useAuth } from "@/app/context/AuthContext";
import { wishlistService } from "@/services/wishlistService";

/**
 * Hydrates the Redux wishlist count from localStorage (offline) or API (online).
 * This keeps the navbar heart counter accurate in both states.
 */
export default function WishlistHydration() {
  const dispatch = useDispatch();
  const { user, loading } = useAuth();

  useEffect(() => {
    if (loading) return;

    if (!user) {
      // Offline: populate Redux from localStorage so navbar counter works
      const local = getLocalWishlist();
      dispatch(
        setWishlistItems(
          local.map((i) => ({
            id: i.product_id,
            product_id: i.product_id,
            product_title: "",
            product_slug: "",
            product_image: null,
            price: 0,
            quantity: 1,
            color: i.color || null,
            user: "",
            product: {} as any,
            created_at: "",
            updated_at: "",
          }))
        )
      );
    } else {
      // Online: fetch from API and populate Redux
      wishlistService.get().then((data) => {
        const items = Array.isArray(data) ? data : (data.items || []);
        dispatch(setWishlistItems(items));
      }).catch(() => {});
    }
  }, [user, loading, dispatch]);

  // Re-sync after login sync completes
  useEffect(() => {
    const handleSynced = () => {
      wishlistService.get().then((data) => {
        const items = Array.isArray(data) ? data : (data.items || []);
        dispatch(setWishlistItems(items));
      }).catch(() => {});
    };
    window.addEventListener("cart-wishlist-synced", handleSynced);
    return () => window.removeEventListener("cart-wishlist-synced", handleSynced);
  }, [dispatch]);

  return null;
}
