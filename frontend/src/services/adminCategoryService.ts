import apiClient from "@/lib/api-client";

export const adminCategoryService = {
  getCategories: async () => {
    const res = await apiClient.get("/catalog/admin/categories/all/");
    return res.data?.results ?? res.data ?? [];
  },
  getCategory: async (id: string) => {
    const res = await apiClient.get(`/catalog/admin/categories/${id}/`);
    return res.data;
  },
  createCategory: async (data: any) => {
    const res = await apiClient.post("/catalog/admin/categories/create/", data);
    return res.data;
  },
  updateCategory: async (id: string, data: any) => {
    const res = await apiClient.put(`/catalog/admin/categories/${id}/update/`, data);
    return res.data;
  },
  deleteCategory: async (id: string) => {
    const res = await apiClient.delete(`/catalog/admin/categories/${id}/delete/`);
    return res.data;
  }
};
