"use client";
import { useEffect } from "react";
import { useAuth } from "@/app/context/AuthContext";
import { useAppDispatch } from "@/redux/hooks";
import {
  fetchCart,
  loadCartFromStorage as loadCartFromStorageAction,
} from "@/redux/features/cart-slice";
import { loadCartFromStorage } from "@/lib/cartStorage";

/**
 * CartHydration component loads cart from localStorage after initial render
 * This prevents SSR hydration mismatches
 */
export default function CartHydration() {
    const dispatch = useAppDispatch();
    const { user, loading } = useAuth();

    useEffect(() => {
        // Load cart from localStorage only on client-side after hydration
        const savedCart = loadCartFromStorage();
        if (savedCart.length > 0) {
            dispatch(loadCartFromStorageAction(savedCart));
        }
    }, [dispatch]);

    useEffect(() => {
        if (loading || !user) return;
        dispatch(fetchCart());
    }, [loading, user, dispatch]);

    useEffect(() => {
        const handleSynced = () => {
            if (!user) return;
            dispatch(fetchCart());
        };
        window.addEventListener("cart-wishlist-synced", handleSynced);
        return () => window.removeEventListener("cart-wishlist-synced", handleSynced);
    }, [dispatch, user]);

    return null; // This component doesn't render anything
}
