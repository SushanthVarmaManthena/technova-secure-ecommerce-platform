import apiClient from "@/lib/api-client";
import { WishlistItem } from "@/types/wishlistItem";
import { 
    getLocalWishlist, 
    removeFromLocalWishlist, 
    toggleLocalWishlist, 
    clearLocalWishlist,
    isInLocalWishlist,
    LocalWishlistItem 
} from "@/lib/localStorage";
import { productService } from "./productService";
import { toAbsoluteMediaUrl } from "@/utils/mediaUrl";

const normalizeWishlistResponse = (data: any): { items: WishlistItem[] } => {
    const normalizeItem = (item: any): WishlistItem => {
        const product = item?.product || {};
        return {
            ...item,
            product_id: item?.product_id || item?.productId || product?.id || "",
            product_title: item?.product_title || item?.productTitle || product?.title || "Unknown Product",
            product_slug: item?.product_slug || item?.productSlug || product?.slug || "",
            product_image: toAbsoluteMediaUrl(item?.product_image || item?.productImage || product?.variants?.[0]?.image || product?.image || null),
        } as WishlistItem;
    };

    if (Array.isArray(data)) return { items: data.map(normalizeItem) };
    if (Array.isArray(data?.items)) return { items: data.items.map(normalizeItem) };
    if (Array.isArray(data?.results)) return { items: data.results.map(normalizeItem) };
    return { items: [] };
};

// Helper function to convert local wishlist item to full wishlist item
const enrichLocalWishlistItem = async (localItem: LocalWishlistItem): Promise<WishlistItem> => {
    try {
        // Fetch product details to enrich the wishlist item
        const product = await productService.getById(localItem.product_id);
        return {
            id: `local_${localItem.product_id}`,
            user: "",
            product_id: localItem.product_id,
            product_title: product.title,
            product_slug: product.slug,
            product_image: toAbsoluteMediaUrl(product.variants?.[0]?.image || product.image || null),
            price: product.discounted_price || product.price,
            quantity: product.stock_quantity || 1,
            color: localItem.color || null,
            product: product as any,
            created_at: "",
            updated_at: "",
        };
    } catch (error) {
        console.error('Error enriching wishlist item:', error);
        // Return minimal wishlist item if product fetch fails
        return {
            id: `local_${localItem.product_id}`,
            user: "",
            product_id: localItem.product_id,
            product_title: 'Unknown Product',
            product_slug: '',
            product_image: null,
            price: 0,
            quantity: 1,
            color: localItem.color || null,
            product: {} as any,
            created_at: "",
            updated_at: "",
        };
    }
};

export const wishlistService = {
    // Get wishlist - works for both guest and authenticated users
    get: async () => {
        try {
            const response = await apiClient.get("/cart-wishlist/wishlist/");
            return normalizeWishlistResponse(response.data);
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: return localStorage wishlist in API format
                const localItems = getLocalWishlist();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalWishlistItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Toggle item - handles both authenticated and guest users
    toggleItem: async (productId: string) => {
        try {
            const response = await apiClient.post("/cart-wishlist/wishlist/toggle/", { 
                product_id: productId 
            });
            return {
                ...response.data,
                ...normalizeWishlistResponse(response.data),
            };
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: toggle in localStorage
                const result = toggleLocalWishlist(productId);
                
                // Return enriched wishlist items
                const enrichedItems = await Promise.all(
                    result.items.map(item => enrichLocalWishlistItem(item))
                );
                return { 
                    items: enrichedItems,
                    action: result.action 
                };
            }
            throw error;
        }
    },

    // Remove item
    removeItem: async (itemId: string, productId: string) => {
        try {
            // Use toggle endpoint to remove item
            const response = await apiClient.post("/cart-wishlist/wishlist/toggle/", { 
                product_id: productId 
            });
            return {
                ...response.data,
                ...normalizeWishlistResponse(response.data),
            };
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: remove from localStorage
                removeFromLocalWishlist(productId);
                
                // Return enriched wishlist items
                const localItems = getLocalWishlist();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalWishlistItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Check if item is in wishlist
    isInWishlist: async (productId: string): Promise<boolean> => {
        try {
            const data = await wishlistService.get();
            return data.items?.some((item: WishlistItem) => item.product_id === productId) || false;
        } catch (error) {
            // Fallback to localStorage for guest users
            return isInLocalWishlist(productId);
        }
    },

    // Sync local wishlist with backend on login
    syncWishlist: async () => {
        const localItems = getLocalWishlist();
        if (localItems.length === 0) return { items: [] };

        try {
            const response = await apiClient.post("/cart-wishlist/wishlist/sync/", {
                items: localItems
            });
            
            // Clear local storage after successful sync
            clearLocalWishlist();
            return response.data;
        } catch (error) {
            console.error('Wishlist sync failed:', error);
            throw error;
        }
    },

    // Clear wishlist (both API and localStorage)
    clear: async () => {
        try {
            const response = await apiClient.delete("/cart-wishlist/wishlist/clear/");
            return response.data;
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: clear localStorage
                clearLocalWishlist();
                return { items: [] };
            }
            throw error;
        }
    }
};
