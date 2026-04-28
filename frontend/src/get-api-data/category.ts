import { categoryService } from "@/services/categoryService";

// get all categories
export const getCategories = async () => {
  try {
    return await categoryService.getAll();
  } catch (error) {
    console.error("Error fetching categories:", error);
    return [];
  }
};

// GET CATEGORY BY SLUG
export const getCategoryBySlug = async (slug: string) => {
  try {
    return await categoryService.getBySlug(slug);
  } catch (error) {
    console.error("Error fetching category by slug:", error);
    return null;
  }
};

// GET CATEGORY BY ID
export const getCategoryById = async (id: string) => {
  try {
    // If backend doesn't support getById, we fallback to list
    const data = await categoryService.getAll();
    return data.find((c: any) => c.id === id);
  } catch (error) {
    console.error("Error fetching category by id:", error);
    return null;
  }
};