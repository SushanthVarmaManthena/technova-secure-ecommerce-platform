import apiClient from "@/lib/api-client";

export const categoryService = {
    getAll: async () => {
        const response = await apiClient.get("/catalog/categories/");
        // Handle paginated response with results array
        if (response.data && Array.isArray(response.data.results)) {
            return response.data.results;
        }
        // Handle direct array response
        if (Array.isArray(response.data)) {
            return response.data;
        }
        return [];
    },
    getBySlug: async (slug: string) => {
        const response = await apiClient.get(`/catalog/categories/${slug}/`);
        return response.data;
    },
    getById: async (id: string) => {
        const response = await apiClient.get(`/catalog/categories/id/${id}/`);
        return response.data;
    },
};
