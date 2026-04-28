import apiClient from "@/lib/api-client";

export const adminProductService = {
  getProducts: async (page: number = 1) => {
    const res = await apiClient.get(`/catalog/admin/products/?page=${page}`);
    return res.data;
  },
  getProduct: async (id: string) => {
    const res = await apiClient.get(`/catalog/admin/products/${id}/`);
    return res.data;
  },
  createProduct: async (data: any) => {
    const res = await apiClient.post("/catalog/admin/products/create/", data);
    return res.data;
  },
  updateProduct: async (id: string, data: any) => {
    const res = await apiClient.put(`/catalog/admin/products/${id}/update/`, data);
    return res.data;
  },
  deleteProduct: async (id: string) => {
    const res = await apiClient.delete(`/catalog/admin/products/${id}/delete/`);
    return res.data;
  }
};
