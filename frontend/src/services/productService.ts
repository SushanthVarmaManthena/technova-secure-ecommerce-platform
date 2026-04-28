import apiClient from "@/lib/api-client";
import { toAbsoluteMediaUrl } from "@/utils/mediaUrl";

// Types for paginated response
export interface PaginatedResponse<T> {
    count: number;
    next: string | null;
    previous: string | null;
    results: T[];
}

export interface ProductListResponse {
    count: number;
    next: string | null;
    previous: string | null;
    results: any[];
}

// Helper to extract results from paginated response
const extractResults = (response: any) => {
    const normalizeProduct = (product: any) => {
        if (!product || typeof product !== "object") return product;
        const variants = Array.isArray(product.variants) ? product.variants : [];

        return {
            ...product,
            image: toAbsoluteMediaUrl(product.image),
            variants: variants.map((variant: any) => ({
                ...variant,
                image: toAbsoluteMediaUrl(variant?.image),
            })),
        };
    };

    if (response.data && Array.isArray(response.data.results)) {
        return response.data.results.map(normalizeProduct);
    }
    if (Array.isArray(response.data)) {
        return response.data.map(normalizeProduct);
    }
    return [];
};

// Helper to get full paginated response
export const getPaginatedResponse = (response: any): ProductListResponse | null => {
    if (response.data && typeof response.data.count === 'number' && Array.isArray(response.data.results)) {
        return response.data;
    }
    return null;
};

export const productService = {
    getNewArrivals: async () => {
        const response = await apiClient.get("/catalog/products/", { params: { is_new_arrival: 'true' } });
        return extractResults(response);
    },
    getBestSelling: async () => {
        const response = await apiClient.get("/catalog/products/", { params: { is_best_seller: 'true' } });
        return extractResults(response);
    },
    getFeatured: async () => {
        const response = await apiClient.get("/catalog/products/", { params: { is_featured: 'true' } });
        return extractResults(response);
    },
    getAll: async (params?: any) => {
        const apiParams = { ...params };

        // Translate price range "min-max" or "min+" into min_price / max_price
        if (apiParams.price) {
            const price: string = apiParams.price;
            delete apiParams.price;
            if (price.endsWith("+")) {
                apiParams.min_price = price.slice(0, -1);
            } else if (price.includes("-")) {
                const [min, max] = price.split("-");
                if (min) apiParams.min_price = min;
                if (max) apiParams.max_price = max;
            }
        }

        const response = await apiClient.get("/catalog/products/", { params: apiParams });
        return extractResults(response);
    },
    // Get all products with full pagination info (count, next, previous)
    getAllWithPagination: async (params?: any): Promise<ProductListResponse> => {
        const apiParams = { ...params };

        // Translate price range "min-max" or "min+" into min_price / max_price
        if (apiParams.price) {
            const price: string = apiParams.price;
            delete apiParams.price;
            if (price.endsWith("+")) {
                apiParams.min_price = price.slice(0, -1);
            } else if (price.includes("-")) {
                const [min, max] = price.split("-");
                if (min) apiParams.min_price = min;
                if (max) apiParams.max_price = max;
            }
        }

        const response = await apiClient.get("/catalog/products/", { params: apiParams });
        return response.data;
    },
    // Load more products from a specific page URL
    getMoreProducts: async (nextUrl: string): Promise<any[]> => {
        // Extract the path and params from the full URL
        const url = new URL(nextUrl);
        const path = url.pathname.replace('/api/v1', '');
        const params = Object.fromEntries(url.searchParams);
        
        const response = await apiClient.get(path, { params });
        return extractResults(response);
    },
    getBySlug: async (slug: string) => {
        const response = await apiClient.get(`/catalog/products/s/${slug}/`);
        const product = response.data || {};
        return {
            ...product,
            image: toAbsoluteMediaUrl(product.image),
            variants: Array.isArray(product.variants)
                ? product.variants.map((variant: any) => ({
                    ...variant,
                    image: toAbsoluteMediaUrl(variant?.image),
                }))
                : product.variants,
        };
    },
    getById: async (id: string) => {
        const response = await apiClient.get(`/catalog/products/i/${id}/`);
        const product = response.data || {};
        return {
            ...product,
            image: toAbsoluteMediaUrl(product.image),
            variants: Array.isArray(product.variants)
                ? product.variants.map((variant: any) => ({
                    ...variant,
                    image: toAbsoluteMediaUrl(variant?.image),
                }))
                : product.variants,
        };
    },
    getRelated: async (id: string) => {
        const response = await apiClient.get(`/catalog/products/${id}/related/`);
        return response.data;
    },
};
