import { contentService } from "@/services/contentService";
import { HeroBanner } from "@/types/hero";

// get hero banners
export const getHeroBanners = async (): Promise<HeroBanner[]> => {
  try {
    const banners = await contentService.getHeroBanners();
    return banners || [];
  } catch (error) {
    console.error("Error fetching hero banners:", error);
    // Return empty array to prevent component crashes
    return [];
  }
};

// get hero sliders
export const getHeroSliders = async () => {
  try {
    const sliders = await contentService.getHeroSliders();
    return sliders || [];
  } catch (error) {
    console.error("Error fetching hero sliders:", error);
    return [];
  }
};

// single hero banner
export const getSingleHeroBanner = async (id: string): Promise<HeroBanner | null> => {
  try {
    const data = await contentService.getHeroBanners();
    return data?.find((b: HeroBanner) => b.id === id) || null;
  } catch (error) {
    console.error("Error fetching single hero banner:", error);
    return null;
  }
};
