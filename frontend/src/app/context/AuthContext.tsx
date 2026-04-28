"use client";

import React, { createContext, useContext, useEffect, useState, useCallback, useRef } from "react";
import apiClient from "@/lib/api-client";
import { useRouter } from "next/navigation";
import { useAppDispatch } from "@/redux/hooks";
import { fetchCart } from "@/redux/features/cart-slice";
import { setWishlistItems, removeAllItemsFromWishlist } from "@/redux/features/wishlist-slice";
import { getLocalCart, clearLocalCart, getLocalWishlist, clearLocalWishlist, getLocalStorageData } from "@/lib/localStorage";
import toast from "react-hot-toast";

export interface User {
    id: string;
    email: string;
    name?: string;
    first_name?: string;
    last_name?: string;
    phone_number?: string;
    image?: string | null;
    banner_image?: string | null;
    is_staff: boolean;
    is_superuser: boolean;
    is_verified: boolean;
    mfa_enabled: boolean;
    mfa_method?: string;
    email_notifications?: boolean;
    sms_notifications?: boolean;
    newsletter?: boolean;
    created_at?: string;
    date_joined?: string;
}

export interface UserProfile {
    bio?: string;
    website?: string;
    location?: string;
    date_of_birth?: string | null;
    updated_at?: string;
}

export interface SyncData {
    cart: any[];
    wishlist: any[];
}

interface AuthContextType {
    user: User | null;
    loading: boolean;
    isAdmin: boolean;
    isCustomer: boolean;
    login: () => Promise<User | null>;
    logout: () => Promise<void>;
    refreshUser: () => Promise<void>;
    registerSyncCallback: (callback: (data: SyncData) => void) => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
    const [user, setUser] = useState<User | null>(null);
    const [loading, setLoading] = useState(true);
    const [justLoggedIn, setJustLoggedIn] = useState(false);
    const router = useRouter();
    const dispatch = useAppDispatch();
    const syncCallbackRef = useRef<((data: SyncData) => void) | null>(null);

    // Check if user is admin (staff or superuser)
    const isAdmin = user?.is_staff === true || user?.is_superuser === true;

    // Check if user is a regular customer (authenticated but not admin)
    const isCustomer = user !== null && !isAdmin;

    const fetchUser = async () => {
        setLoading(true);
        try {
            const response = await apiClient.get("/accounts/me/");
            setUser(response.data);
            return response.data;
        } catch (error) {
            setUser(null);
            return null;
        } finally {
            setLoading(false);
        }
    };

    const handleSyncComplete = useCallback((data: SyncData) => {
        if (syncCallbackRef.current) {
            syncCallbackRef.current(data);
        }
        // Dispatch custom event for components to listen
        if (typeof window !== 'undefined') {
            window.dispatchEvent(new CustomEvent('cart-wishlist-synced', { detail: data }));
        }
    }, []);

    const registerSyncCallback = useCallback((callback: (data: SyncData) => void) => {
        syncCallbackRef.current = callback;
    }, []);

    // Check if user is authenticated on mount
    useEffect(() => {
        fetchUser();
    }, []);

    // Handle redirect after login
    useEffect(() => {
        if (justLoggedIn && user) {
            // Sync local storage data with backend
            const localData = getLocalStorageData();
            const cartPayload = (localData.cart || []).map((item: any) => ({
                product_id: item.product_id || item.productId || "",
                quantity: Number(item.quantity || 1),
                color: item.color || "",
                size: item.size || "",
            })).filter((item: any) => Boolean(item.product_id));
            
            const wishlistPayload = (localData.wishlist || []).map((item: any) => ({
                product_id: item.product_id || item.productId || "",
            })).filter((item: any) => Boolean(item.product_id));

            const doSync = async () => {
                try {
                    let syncedData = { synced: false, cart: [] as any[], wishlist: [] as any[] };
                    
                    if (cartPayload.length > 0 || wishlistPayload.length > 0) {
                        const response = await apiClient.post("/cart-wishlist/sync/", {
                            cart: cartPayload,
                            wishlist: wishlistPayload,
                        });
                        
                        clearLocalCart();
                        clearLocalWishlist();
                        
                        syncedData = {
                            synced: true,
                            cart: response.data.cart || [],
                            wishlist: response.data.wishlist || [],
                        };
                    }
                    
                    // Always fetch cart and wishlist from API to ensure consistency
                    const [cartRes, wishlistRes] = await Promise.all([
                        apiClient.get("/cart-wishlist/cart/"),
                        apiClient.get("/cart-wishlist/wishlist/"),
                    ]);
                    
                    const apiCart = cartRes.data?.results || cartRes.data?.items || cartRes.data || [];
                    const apiWishlist = wishlistRes.data?.results || wishlistRes.data?.items || wishlistRes.data || [];
                    
                    // Update Redux state with API data
                    dispatch(fetchCart());
                    dispatch(setWishlistItems(apiWishlist));
                    toast.success("Cart & wishlist synced!");
                    
                    handleSyncComplete({ 
                        cart: apiCart, 
                        wishlist: apiWishlist 
                    });
                    
                    return syncedData;
                } catch (error) {
                    console.error('Sync error:', error);
                    return { synced: false, cart: [] as any[], wishlist: [] as any[] };
                }
            };

            doSync()
                .then(() => {
                    // If MFA is required, always route to MFA setup first.
                    if (user.is_verified && !user.mfa_enabled) {
                        router.replace("/setup-mfa?mandatory=true");
                    } else if (user.is_staff || user.is_superuser) {
                        router.replace("/admin/dashboard");
                    } else {
                        router.replace("/dashboard");
                    }
                    setJustLoggedIn(false);
                });
        }
    }, [justLoggedIn, user, router, handleSyncComplete, dispatch]);

    const login = async () => {
        // Mark that login was just attempted - the useEffect will handle redirect
        setJustLoggedIn(true);
        let data: User | null = null;

        // Small retry window to handle cookie propagation delays right after auth responses.
        for (let attempt = 0; attempt < 3 && !data; attempt++) {
            data = await fetchUser();
            if (!data && attempt < 2) {
                await new Promise((resolve) => setTimeout(resolve, 250 * (attempt + 1)));
            }
        }

        if (data && typeof window !== 'undefined') {
            window.sessionStorage.removeItem("auth_refresh_blocked");
            window.sessionStorage.removeItem("auth_redirected");
        } else {
            setJustLoggedIn(false);
        }
        return data;
    };

    const logout = async () => {
        try {
            // Call logout endpoint to clear cookies on backend
            await apiClient.post("/auth/logout/");
        } catch (error) {
            console.error('Logout error:', error);
        } finally {
            // Clear user state regardless of API call success
            setUser(null);
            router.push("/signin");
        }
    };

    const refreshUser = async () => {
        await fetchUser();
    };

    return (
        <AuthContext.Provider value={{
            user,
            loading,
            isAdmin,
            isCustomer,
            login,
            logout,
            refreshUser,
            registerSyncCallback
        }}>
            {children}
        </AuthContext.Provider>
    );
};

export const useAuth = () => {
    const context = useContext(AuthContext);
    if (context === undefined) {
        throw new Error("useAuth must be used within an AuthProvider");
    }
    return context;
};
