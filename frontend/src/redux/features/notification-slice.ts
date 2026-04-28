import { createSlice, PayloadAction } from "@reduxjs/toolkit";
import type { Notification } from "@/types/notification";

interface NotificationState {
  notifications: Notification[];
  unreadCount: number;
  loading: boolean;
  error: string | null;
}

const initialState: NotificationState = {
  notifications: [],
  unreadCount: 0,
  loading: false,
  error: null,
};

const notificationSlice = createSlice({
  name: "notifications",
  initialState,
  reducers: {
    setNotifications(state, action: PayloadAction<Notification[]>) {
      state.notifications = action.payload;
    },

    addNotification(state, action: PayloadAction<Notification>) {
      // Guard against duplicate pushes (e.g., reconnect races / repeated events).
      if (state.notifications.some((n) => n.id === action.payload.id)) {
        return;
      }
      state.notifications.unshift(action.payload);
      if (!action.payload.is_read) {
        state.unreadCount += 1;
      }
    },

    setUnreadCount(state, action: PayloadAction<number>) {
      state.unreadCount = action.payload;
    },

    markAsReadOptimistic(state, action: PayloadAction<string>) {
      const notification = state.notifications.find((n) => n.id === action.payload);
      if (notification && !notification.is_read) {
        notification.is_read = true;
        notification.read_at = new Date().toISOString();
        state.unreadCount = Math.max(0, state.unreadCount - 1);
      }
    },

    revertMarkAsRead(state, action: PayloadAction<string>) {
      const notification = state.notifications.find((n) => n.id === action.payload);
      if (notification) {
        notification.is_read = false;
        notification.read_at = null;
        state.unreadCount += 1;
      }
    },

    markAllAsReadOptimistic(state) {
      state.notifications.forEach((n) => {
        n.is_read = true;
        n.read_at = new Date().toISOString();
      });
      state.unreadCount = 0;
    },

    revertMarkAllAsRead(state, action: PayloadAction<Notification[]>) {
      state.notifications = action.payload;
      state.unreadCount = action.payload.filter((n) => !n.is_read).length;
    },

    setLoading(state, action: PayloadAction<boolean>) {
      state.loading = action.payload;
    },

    setError(state, action: PayloadAction<string | null>) {
      state.error = action.payload;
    },
  },
});

export const {
  setNotifications,
  addNotification,
  setUnreadCount,
  markAsReadOptimistic,
  revertMarkAsRead,
  markAllAsReadOptimistic,
  revertMarkAllAsRead,
  setLoading,
  setError,
} = notificationSlice.actions;

export default notificationSlice.reducer;
