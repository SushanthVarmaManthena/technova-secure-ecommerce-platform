import apiClient from "@/lib/api-client";
import type { Notification, PaginatedNotifications } from "@/types/notification";

export const notificationService = {
  getNotifications: async (page = 1): Promise<PaginatedNotifications> => {
    const response = await apiClient.get("/notifications/", { params: { page } });
    return response.data;
  },

  getUnreadCount: async (): Promise<{ count: number }> => {
    const response = await apiClient.get("/notifications/unread-count/");
    return response.data;
  },

  markAsRead: async (id: string): Promise<Notification> => {
    const response = await apiClient.patch(`/notifications/${id}/read/`);
    return response.data;
  },

  markAllAsRead: async (): Promise<void> => {
    await apiClient.post("/notifications/mark-all-read/");
  },
};
