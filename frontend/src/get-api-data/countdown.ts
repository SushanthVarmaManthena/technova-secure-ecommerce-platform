import { contentService } from "@/services/contentService";

export const getCountdowns = async () => {
  try {
    return await contentService.getCountdowns();
  } catch (error) {
    console.error("Error fetching countdowns:", error);
    return [];
  }
};