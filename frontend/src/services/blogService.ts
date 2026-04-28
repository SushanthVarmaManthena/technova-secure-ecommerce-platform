import apiClient from "@/lib/api-client";

export const blogService = {
    getBlogs: async (params?: any) => {
        const response = await apiClient.get("/blog/", { params });
        // console.log("Fetched blogs:", response.data);
        return response.data;
    },
    getBlogBySlug: async (slug: string) => {
        const response = await apiClient.get(`/blog/${slug}/`);
        return response.data;
    },
    getCategories: async () => {
        const response = await apiClient.get("/blog/categories/");
        return response.data;
    },
    getRecentBlogs: async (limit: number = 3) => {
        const response = await apiClient.get("/blog/recent/", { params: { limit } });
        return response.data;
    },
};
