import apiClient from "@/lib/api-client";

export const adminCustomerService = {
  getCustomers: async () => {
    const res = await apiClient.get("/accounts/admin/users/");
    return res.data?.results ?? res.data ?? [];
  },
  getCustomer: async (id: string) => {
    const res = await apiClient.get(`/accounts/admin/users/${id}/`);
    return res.data;
  },
  updateCustomerRoles: async (id: string, data: any) => {
    const res = await apiClient.patch(`/accounts/admin/users/${id}/roles/`, data);
    return res.data;
  },
  activateCustomer: async (id: string) => {
    const res = await apiClient.post(`/accounts/admin/users/${id}/activate/`);
    return res.data;
  },
  deactivateCustomer: async (id: string) => {
    const res = await apiClient.post(`/accounts/admin/users/${id}/deactivate/`);
    return res.data;
  }
};
