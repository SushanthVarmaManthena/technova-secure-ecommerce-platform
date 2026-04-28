import apiClient from "@/lib/api-client";
import { 
    getLocalCart, 
    addToLocalCart, 
    removeFromLocalCart, 
    updateLocalCartQuantity, 
    clearLocalCart,
    LocalCartItem 
} from "@/lib/localStorage";
import { productService } from "./productService";
import { toAbsoluteMediaUrl } from "@/utils/mediaUrl";

// Enhanced cart item type that matches API response
export interface CartItem {
    id: string;
    product_id: string;
    product_title: string;
    product_slug: string;
    product_image: string | null;
    price: number;
    quantity: number;
    color: string | null;
    size: string | null;
    stock_quantity?: number;
    created_at?: string;
    updated_at?: string;
}

const getProductImage = (product: any): string | null => {
    if (!product) return null;
    const variants = product.variants || [];
    const defaultVariant = variants.find((v: any) => v?.is_default) || variants[0];
    return toAbsoluteMediaUrl(defaultVariant?.image || product?.image);
};

const normalizeCartItem = (item: any): CartItem => {
    const product = item?.product || {};
    const resolvedPrice =
        item?.price ??
        product?.discounted_price ??
        product?.price ??
        0;

    return {
        id: item?.id,
        product_id: item?.product_id || item?.productId || product?.id || "",
        product_title: item?.product_title || item?.productTitle || product?.title || "Unknown Product",
        product_slug: item?.product_slug || item?.productSlug || product?.slug || "",
        product_image: toAbsoluteMediaUrl(item?.product_image || item?.productImage || getProductImage(product)),
        price: Number(resolvedPrice) || 0,
        quantity: Number(item?.quantity || 1),
        color: item?.color || null,
        size: item?.size || null,
        stock_quantity: product?.stock_quantity ?? item?.stock_quantity,
        created_at: item?.created_at,
        updated_at: item?.updated_at,
    };
};

const normalizeCartResponse = (data: any): { items: CartItem[] } => {
    if (Array.isArray(data)) {
        return { items: data.map(normalizeCartItem) };
    }
    if (Array.isArray(data?.items)) {
        return { items: data.items.map(normalizeCartItem) };
    }
    if (Array.isArray(data?.results)) {
        return { items: data.results.map(normalizeCartItem) };
    }
    if (data && typeof data === "object" && data.id) {
        return { items: [normalizeCartItem(data)] };
    }
    return { items: [] };
};

// Helper function to convert local cart item to full cart item
const enrichLocalCartItem = async (localItem: LocalCartItem): Promise<CartItem> => {
    try {
        // Fetch product details to enrich the cart item
        const product = await productService.getById(localItem.product_id);
        return {
            id: `local_${localItem.product_id}_${localItem.color || 'default'}_${localItem.size || 'default'}`,
            product_id: localItem.product_id,
            product_title: product.title,
            product_slug: product.slug,
            product_image: toAbsoluteMediaUrl(product.variants?.[0]?.image || product.image || null),
            price: parseFloat(product.discounted_price || product.price),
            quantity: localItem.quantity,
            color: localItem.color || null,
            size: localItem.size || null,
            stock_quantity: product.stock_quantity,
        };
    } catch (error) {
        console.error('Error enriching cart item:', error);
        // Return minimal cart item if product fetch fails
        return {
            id: `local_${localItem.product_id}_${localItem.color || 'default'}_${localItem.size || 'default'}`,
            product_id: localItem.product_id,
            product_title: 'Unknown Product',
            product_slug: '',
            product_image: null,
            price: 0,
            quantity: localItem.quantity,
            color: localItem.color || null,
            size: localItem.size || null,
        };
    }
};

export const cartService = {
    // Get cart - works for both guest and authenticated users
    get: async () => {
        try {
            const response = await apiClient.get("/cart-wishlist/cart/");
            return normalizeCartResponse(response.data);
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: return localStorage cart in API format
                const localItems = getLocalCart();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalCartItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Add item - handles both authenticated and guest users
    addItem: async (productId: string, quantity: number, color?: string, size?: string) => {
        try {
            await apiClient.post("/cart-wishlist/cart/add/", { 
                product_id: productId, 
                quantity, 
                color, 
                size 
            });
            const cartResponse = await apiClient.get("/cart-wishlist/cart/");
            return normalizeCartResponse(cartResponse.data);
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: add to localStorage
                const localItem: LocalCartItem = {
                    product_id: productId,
                    quantity,
                    color,
                    size
                };
                addToLocalCart(localItem);
                
                // Return enriched cart items
                const localItems = getLocalCart();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalCartItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Update item quantity
    updateItem: async (itemId: string, quantity: number) => {
        try {
            await apiClient.patch(`/cart-wishlist/cart/update/${itemId}/`, { 
                quantity 
            });
            const cartResponse = await apiClient.get("/cart-wishlist/cart/");
            return normalizeCartResponse(cartResponse.data);
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: update localStorage
                // Extract productId, color, size from itemId (format: local_productId_color_size)
                const parts = itemId.replace('local_', '').split('_');
                const productId = parts[0];
                const color = parts[1] !== 'default' ? parts[1] : undefined;
                const size = parts[2] !== 'default' ? parts[2] : undefined;
                
                updateLocalCartQuantity(productId, quantity, color, size);
                
                // Return enriched cart items
                const localItems = getLocalCart();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalCartItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Remove item
    removeItem: async (itemId: string) => {
        try {
            await apiClient.delete(`/cart-wishlist/cart/remove/${itemId}/`);
            const cartResponse = await apiClient.get("/cart-wishlist/cart/");
            return normalizeCartResponse(cartResponse.data);
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: remove from localStorage
                // Extract productId, color, size from itemId
                const parts = itemId.replace('local_', '').split('_');
                const productId = parts[0];
                const color = parts[1] !== 'default' ? parts[1] : undefined;
                const size = parts[2] !== 'default' ? parts[2] : undefined;
                
                removeFromLocalCart(productId, color, size);
                
                // Return enriched cart items
                const localItems = getLocalCart();
                const enrichedItems = await Promise.all(
                    localItems.map(item => enrichLocalCartItem(item))
                );
                return { items: enrichedItems };
            }
            throw error;
        }
    },

    // Sync local cart with backend on login
    syncCart: async () => {
        const localItems = getLocalCart();
        if (localItems.length === 0) return { items: [] };

        try {
            const response = await apiClient.post("/cart-wishlist/sync/", {
                items: localItems
            });
            
            // Clear local storage after successful sync
            clearLocalCart();
            return response.data;
        } catch (error) {
            console.error('Cart sync failed:', error);
            throw error;
        }
    },

    // Clear cart (both API and localStorage)
    clear: async () => {
        try {
            await apiClient.delete("/cart-wishlist/cart/clear/");
            return { items: [] };
        } catch (error: any) {
            if (error.response?.status === 401) {
                // Guest user: clear localStorage
                clearLocalCart();
                return { items: [] };
            }
            throw error;
        }
    }
};
