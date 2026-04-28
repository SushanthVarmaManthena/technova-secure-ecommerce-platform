import { reviewService } from "@/services/reviewService";

export const getReviews = async (productSlug: string) => {
  try {
    const data = await reviewService.getByProductSlug(productSlug);
    return {
      reviews: data.reviews,
      avgRating: data.avgRating,
      totalRating: data.totalRating,
    };
  } catch (error) {
    console.error("Error fetching reviews:", error);
    return {
      reviews: [],
      avgRating: 0,
      totalRating: 0,
    };
  }
};
