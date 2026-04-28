import apiClient from "@/lib/api-client";

export interface ReviewData {
  product: string;
  ratings: number;
  comment: string;
}

export const reviewService = {
    getByProductSlug: async (slug: string) => {
        const response = await apiClient.get(`/catalog/products/${slug}/reviews/`);
        return response.data;
    },
    create: async (reviewData: ReviewData) => {
        const response = await apiClient.post("/catalog/reviews/create/", reviewData);
        return response.data;
    },
    submitReview: async (reviewData: any) => {
        const response = await apiClient.post("/catalog/reviews/create/", reviewData);
        return response.data;
    },
    getMyReviews: async () => {
        const response = await apiClient.get("/catalog/reviews/me/");
        return response.data.results ?? response.data;
    },
};
