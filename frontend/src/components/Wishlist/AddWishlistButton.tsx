"use client";

import { HeartIcon, HeartSolid } from "@/assets/icons";
import { Product } from "@/types/product";
import { useEffect, useState } from "react";
import Tooltip from "../Common/Tooltip";
import toast from "react-hot-toast";
import { wishlistService } from "@/services/wishlistService";
import { useAuth } from "@/app/context/AuthContext";
import { useDispatch } from "react-redux";
import { AppDispatch } from "@/redux/store";
import { setWishlistItems as setReduxWishlistItems } from "@/redux/features/wishlist-slice";
import { getLocalWishlist, toggleLocalWishlist } from "@/lib/localStorage";

type WishlistItem = {
  id: string;
  product_id: string;
};

type Props = {
  item: Product;
  onWishlistChange?: () => void;
};

const WishlistButton = ({ item, onWishlistChange }: Props) => {
  const { user } = useAuth();
  const dispatch = useDispatch<AppDispatch>();
  const [wishlistItems, setWishlistItems] = useState<WishlistItem[]>([]);
  const [hasMounted, setHasMounted] = useState(false);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    setHasMounted(true);
    if (user) {
      fetchRemoteWishlist();
    } else {
      loadLocalWishlist();
    }
  }, [user]);

  // Re-sync wishlist state when user logs in and sync completes
  useEffect(() => {
    const handleSynced = () => {
      if (user) fetchRemoteWishlist();
    };
    window.addEventListener("cart-wishlist-synced", handleSynced);
    return () => window.removeEventListener("cart-wishlist-synced", handleSynced);
  }, [user]);

  const loadLocalWishlist = () => {
    const local = getLocalWishlist();
    const mapped = local.map((i) => ({ id: i.product_id, product_id: i.product_id }));
    setWishlistItems(mapped);
    // Keep Redux in sync for navbar counter
    dispatch(setReduxWishlistItems(mapped.map((i) => ({
      id: i.product_id, product_id: i.product_id,
      product_title: "", product_slug: "", product_image: null,
      price: 0, quantity: 1, color: null,
      user: "", product: {} as any, created_at: "", updated_at: "",
    }))));
  };

  const fetchRemoteWishlist = async () => {
    try {
      const data = await wishlistService.get();
      const items = Array.isArray(data) ? data : (data.items || []);
      setWishlistItems(items);
      dispatch(setReduxWishlistItems(items));
    } catch (error) {
      console.error("Error fetching wishlist:", error);
      setWishlistItems([]);
    }
  };

  if (!hasMounted) return null;

  const isAlreadyWishListed = wishlistItems.some(
    (wishlistItem) => wishlistItem.product_id === item.id
  );

  const handleWishlistToggle = async () => {
    if (loading) return;
    setLoading(true);

    try {
      if (!user) {
        // Offline: persist to localStorage, sync happens on login
        const { action } = toggleLocalWishlist(item.id);
        loadLocalWishlist();
        toast.success(action === "added" ? "Added to wishlist" : "Removed from wishlist");
        onWishlistChange?.();
        return;
      }

      // Authenticated: hit the API
      const data = await wishlistService.toggleItem(item.id);
      const updated = Array.isArray(data) ? data : (data.items || []);
      setWishlistItems(updated);
      dispatch(setReduxWishlistItems(updated));
      toast.success(isAlreadyWishListed ? "Removed from wishlist" : "Added to wishlist");
      onWishlistChange?.();
    } catch (error) {
      console.error("Error toggling wishlist:", error);
      toast.error("Failed to update wishlist");
    } finally {
      setLoading(false);
    }
  };

  return (
    <Tooltip content="Wishlist" placement="top">
      <button
        onClick={handleWishlistToggle}
        disabled={loading}
        aria-label="button for favorite select"
        className="flex items-center justify-center duration-200 h-[38px] w-[38px] ease-out bg-white border rounded-lg border-gray-3 text-dark hover:text-blue disabled:opacity-50"
      >
        {isAlreadyWishListed ? (
          <HeartSolid />
        ) : (
          <HeartIcon width={16} height={16} />
        )}
      </button>
    </Tooltip>
  );
};

export default WishlistButton;
