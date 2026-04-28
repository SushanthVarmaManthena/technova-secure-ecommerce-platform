import apiClient from "@/lib/api-client";

export const adminOrderService = {
  getOrders: async () => {
    const res = await apiClient.get("/orders/admin/orders/");
    return res.data?.results ?? res.data ?? [];
  },
  getOrder: async (id: string) => {
    const res = await apiClient.get(`/orders/admin/orders/${id}/`);
    return res.data;
  },
  updateOrderStatus: async (id: string, statusText: string) => {
    const res = await apiClient.patch(`/orders/admin/orders/${id}/status/`, { status: statusText });
    return res.data;
  },
  updateOrderTracking: async (id: string, trackingNumber: string, carrier: string) => {
    const res = await apiClient.patch(`/orders/admin/orders/${id}/tracking/`, { tracking_number: trackingNumber, shipping_carrier: carrier });
    return res.data;
  }
};
