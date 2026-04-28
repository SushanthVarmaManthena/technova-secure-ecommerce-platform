import { productService } from "@/services/productService";

// get product for id and title 
export const getProductsIdAndTitle = async () => {
  try {
    const data = await productService.getAll();
    return data.map((p: any) => ({ id: p.id, title: p.title }));
  } catch (error) {
    console.error("Error fetching products id and title:", error);
    return [];
  }
};

// get featured products
export const getFeaturedProducts = async () => {
  try {
    return await productService.getFeatured();
  } catch (error) {
    console.error("Error fetching featured products:", error);
    return [];
  }
};

// get new arrival product
export const getNewArrivalsProduct = async () => {
  try {
    return await productService.getNewArrivals();
  } catch (error) {
    console.error("Error fetching new arrivals:", error);
    return [];
  }
};

// get best selling product
export const getBestSellingProducts = async () => {
  try {
    return await productService.getBestSelling();
  } catch (error) {
    console.error("Error fetching best selling products:", error);
    return [];
  }
};

// get latest product
export const getLatestProducts = async () => {
  try {
    // Backend doesn't have a specific "latest" flag, but we can sort by created_at
    return await productService.getAll({ sort: 'newest' });
  } catch (error) {
    console.error("Error fetching latest products:", error);
    return [];
  }
};

// GET ALL PRODUCTS
export const getAllProducts = async (params?: any) => {
  try {
    return await productService.getAll(params);
  } catch (error) {
    console.error("Error fetching all products:", error);
    return [];
  }
};

// GET PRODUCT BY SLUG
export const getProductBySlug = async (slug: string) => {
  try {
    return await productService.getBySlug(slug);
  } catch (error) {
    console.error("Error fetching product by slug:", error);
    return null;
  }
};

// GET PRODUCT BY ID
export const getProductById = async (productId: string) => {
  try {
    return await productService.getById(productId);
  } catch (error) {
    console.error("Error fetching product by id:", error);
    return null;
  }
};

export const getRelatedProducts = async (category: string, currentProductId: string, productTitle: string) => {
  try {
    return await productService.getRelated(currentProductId);
  } catch (error) {
    console.error("Error fetching related products:", error);
    return [];
  }
};
