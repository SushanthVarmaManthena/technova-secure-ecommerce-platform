"use client";
import type { Notification, NotificationType } from "@/types/notification";

interface NotificationItemProps {
  notification: Notification;
  onMarkAsRead?: (id: string) => void;
}

const TYPE_LABELS: Record<NotificationType, string> = {
  order: "Order",
  product: "Product",
  system: "System",
  promotion: "Promo",
  account: "Account",
};

const TYPE_COLORS: Record<NotificationType, string> = {
  order: "bg-blue-100 text-blue-700",
  product: "bg-green-100 text-green-700",
  system: "bg-gray-100 text-gray-700",
  promotion: "bg-orange-100 text-orange-700",
  account: "bg-purple-100 text-purple-700",
};

function formatRelativeTime(dateStr: string): string {
  const diff = Date.now() - new Date(dateStr).getTime();
  const minutes = Math.floor(diff / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days}d ago`;
  return new Date(dateStr).toLocaleDateString();
}

const NotificationItem = ({ notification, onMarkAsRead }: NotificationItemProps) => {
  const { id, title, message, notification_type, is_read, created_at } = notification;
  const excerpt = message.length > 80 ? message.slice(0, 80) + "…" : message;
  const unreadClass = is_read ? "bg-white" : "bg-blue-50 border-l-4 border-l-blue-400";

  return (
    <div
      data-read={String(is_read)}
      className={`flex gap-3 px-4 py-3 border-b border-gray-100 last:border-0 transition-colors ${unreadClass}`}
    >
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-0.5">
          <span className={`text-[10px] font-semibold px-1.5 py-0.5 rounded ${TYPE_COLORS[notification_type]}`}>
            {TYPE_LABELS[notification_type]}
          </span>
          <span className="text-[11px] text-gray-400 ml-auto shrink-0">
            {formatRelativeTime(created_at)}
          </span>
        </div>
        <p className="text-sm font-medium text-gray-800 leading-snug">{title}</p>
        <p className="text-xs text-gray-500 mt-0.5 leading-snug">{excerpt}</p>
      </div>

      {!is_read && onMarkAsRead && (
        <button
          onClick={() => onMarkAsRead(id)}
          className="shrink-0 self-start mt-1 text-[11px] text-blue-600 hover:text-blue-800 focus:outline-none whitespace-nowrap"
          aria-label="Mark as read"
        >
          Mark read
        </button>
      )}
    </div>
  );
};

export default NotificationItem;
