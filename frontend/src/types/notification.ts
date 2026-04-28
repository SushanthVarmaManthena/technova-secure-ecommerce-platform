export type NotificationType = 'order' | 'product' | 'system' | 'promotion' | 'account';

export interface Notification {
  id: string;
  user: string;
  title: string;
  message: string;
  notification_type: NotificationType;
  channel: string;
  is_read: boolean;
  created_at: string;
  read_at: string | null;
}

export interface PaginatedNotifications {
  count: number;
  next: string | null;
  previous: string | null;
  results: Notification[];
}
