import apiClient from "@/lib/api-client";

export const settingsService = {
    getSeoSettings: async () => {
        const response = await apiClient.get("/settings/seo/");
        return response.data;
    },
    getHeaderSettings: async () => {
        const response = await apiClient.get("/settings/header/");
        return response.data;
    },
};
