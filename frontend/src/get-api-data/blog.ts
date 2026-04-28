import { blogService } from "@/services/blogService";

export const getBlogs = async (params?: any) => {
    try {
        return await blogService.getBlogs(params);
    } catch (error) {
        console.error("Error fetching blogs:", error);
        return [];
    }
};

export const getBlogBySlug = async (slug: string) => {
    try {
        return await blogService.getBlogBySlug(slug);
    } catch (error) {
        console.error("Error fetching blog by slug:", error);
        return null;
    }
};

export const getBlogCategories = async () => {
    try {
        return await blogService.getCategories();
    } catch (error) {
        console.error("Error fetching blog categories:", error);
        return [];
    }
};

export const getRecentBlogs = async (limit: number = 3) => {
    try {
        return await blogService.getRecentBlogs(limit);
    } catch (error) {
        console.error("Error fetching recent blogs:", error);
        return [];
    }
};
