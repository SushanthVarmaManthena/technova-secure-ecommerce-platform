// Admin Dashboard Service
// Provides functions to fetch admin dashboard data from API

import apiClient from "@/lib/api-client";

export interface DashboardStats {
  totalProducts: number;
  totalOrders: number;
  totalCustomers: number;
  totalRevenue: number;
}

export interface RecentOrder {
  id: string;
  customer: string;
  customerEmail: string;
  total: number;
  status: string;
  date: string;
}

export interface SalesData {
  date: string;
  sales: number;
}

export const adminDashboardService = {
  async getStats(): Promise<DashboardStats> {
    try {
      const [productsRes, orderStatsRes, userStatsRes] = await Promise.all([
        apiClient.get("/catalog/admin/products/"),
        apiClient.get("/orders/admin/stats/"),
        apiClient.get("/accounts/admin/stats/"),
      ]);

      return {
        totalProducts: productsRes.data?.count ?? 0,
        totalOrders: orderStatsRes.data?.total_orders ?? 0,
        totalCustomers: userStatsRes.data?.total ?? 0,
        totalRevenue: orderStatsRes.data?.total_revenue ?? 0,
      };
    } catch (error) {
      console.error("Error fetching dashboard stats:", error);
      return { totalProducts: 0, totalOrders: 0, totalCustomers: 0, totalRevenue: 0 };
    }
  },

  async getRecentOrders(limit: number = 5): Promise<RecentOrder[]> {
    try {
      const res = await apiClient.get(`/orders/admin/orders/?page_size=${limit}`);
      const orders: any[] = res.data?.results ?? res.data ?? [];
      return orders.map((o) => ({
        id: o.id,
        customer: `${o.user?.first_name ?? ""} ${o.user?.last_name ?? ""}`.trim() || o.user?.email,
        customerEmail: o.user?.email ?? "",
        total: parseFloat(o.total),
        status: o.status,
        date: o.created_at,
      }));
    } catch (error) {
      console.error("Error fetching recent orders:", error);
      return [];
    }
  },

  async getSalesData(days: number = 7): Promise<SalesData[]> {
    try {
      const res = await apiClient.get(`/orders/admin/orders/?page_size=200`);
      const orders: any[] = res.data?.results ?? res.data ?? [];

      // Aggregate paid/delivered orders by date for the last `days` days
      const cutoff = new Date();
      cutoff.setDate(cutoff.getDate() - days);

      const byDate: Record<string, number> = {};
      for (let i = days - 1; i >= 0; i--) {
        const d = new Date();
        d.setDate(d.getDate() - i);
        byDate[d.toISOString().split("T")[0]] = 0;
      }

      for (const order of orders) {
        if (!["paid", "processing", "shipped", "delivered"].includes(order.status)) continue;
        const dateKey = order.created_at?.split("T")[0];
        if (dateKey && dateKey in byDate) {
          byDate[dateKey] += parseFloat(order.total ?? "0");
        }
      }

      return Object.entries(byDate).map(([date, sales]) => ({ date, sales }));
    } catch (error) {
      console.error("Error fetching sales data:", error);
      return [];
    }
  },
};
