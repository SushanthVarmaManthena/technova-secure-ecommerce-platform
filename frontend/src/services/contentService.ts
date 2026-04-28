import apiClient from "@/lib/api-client";

export const contentService = {
    getHeroBanners: async () => {
        const response = await apiClient.get("/content/hero-banners/");
        return response.data;
    },
    getHeroSliders: async () => {
        const response = await apiClient.get("/content/hero-sliders/");
        return response.data;
    },
    getHeroBannerById: async (id: string) => {
        const response = await apiClient.get(`/content/hero-banners/${id}/`);
        return response.data;
    },
    getCountdowns: async () => {
        const response = await apiClient.get("/content/countdowns/");
        return response.data;
    },
    getTestimonials: async () => {
        const response = await apiClient.get("/content/testimonials/");
        return response.data;
    },
    getPromotionalBanners: async () => {
        const response = await apiClient.get("/content/promotional-banners/");
        return response.data;
    },
    getFeaturedPromotions: async () => {
        const response = await apiClient.get("/content/featured-promotions/");
        return response.data;
    },
};
