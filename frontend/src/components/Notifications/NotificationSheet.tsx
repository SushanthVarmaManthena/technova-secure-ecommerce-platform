"use client";
import { useEffect, useRef } from "react";
import Link from "next/link";
import { useDispatch } from "react-redux";
import { useAppSelector } from "@/redux/store";
import {
  markAsReadOptimistic,
  revertMarkAsRead,
  markAllAsReadOptimistic,
  revertMarkAllAsRead,
  setError,
} from "@/redux/features/notification-slice";
import { notificationService } from "@/services/notificationService";
import NotificationItem from "./NotificationItem";

interface NotificationSheetProps {
  isOpen: boolean;
  onClose: () => void;
}

const NotificationSheet = ({ isOpen, onClose }: NotificationSheetProps) => {
  const dispatch = useDispatch();
  const { notifications, unreadCount } = useAppSelector(
    (state) => state.notificationReducer
  );
  const sheetRef = useRef<HTMLDivElement>(null);
  const recent = notifications.slice(0, 10);

  // Close on outside click
  useEffect(() => {
    if (!isOpen) return;
    const handleClick = (e: MouseEvent) => {
      if (sheetRef.current && !sheetRef.current.contains(e.target as Node)) {
        onClose();
      }
    };
    document.addEventListener("mousedown", handleClick);
    return () => document.removeEventListener("mousedown", handleClick);
  }, [isOpen, onClose]);

  // Close on Escape
  useEffect(() => {
    if (!isOpen) return;
    const handleKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") onClose();
    };
    document.addEventListener("keydown", handleKey);
    return () => document.removeEventListener("keydown", handleKey);
  }, [isOpen, onClose]);

  const handleMarkAsRead = async (id: string) => {
    dispatch(markAsReadOptimistic(id));
    try {
      await notificationService.markAsRead(id);
    } catch {
      dispatch(revertMarkAsRead(id));
      dispatch(setError("Failed to mark notification as read."));
    }
  };

  const handleMarkAllAsRead = async () => {
    const snapshot = [...notifications];
    dispatch(markAllAsReadOptimistic());
    try {
      await notificationService.markAllAsRead();
    } catch {
      dispatch(revertMarkAllAsRead(snapshot));
      dispatch(setError("Failed to mark all notifications as read."));
    }
  };

  return (
    <>
      {/* Backdrop */}
      {isOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/20"
          aria-hidden="true"
        />
      )}

      {/* Sheet */}
      <div
        ref={sheetRef}
        role="dialog"
        aria-label="Notifications"
        aria-modal="true"
        className={`fixed top-0 right-0 h-full w-full max-w-sm bg-white shadow-xl z-50 flex flex-col transition-transform duration-300 ease-in-out ${
          isOpen ? "translate-x-0" : "translate-x-full"
        }`}
      >
        {/* Header */}
        <div className="flex items-center justify-between px-4 py-3 border-b border-gray-200">
          <h2 className="text-base font-semibold text-gray-900">
            Notifications
            {unreadCount > 0 && (
              <span className="ml-2 text-xs font-normal text-gray-500">
                ({unreadCount} unread)
              </span>
            )}
          </h2>
          <div className="flex items-center gap-3">
            {unreadCount > 0 && (
              <button
                onClick={handleMarkAllAsRead}
                className="text-xs text-blue-600 hover:text-blue-800 focus:outline-none"
              >
                Mark all as read
              </button>
            )}
            <button
              onClick={onClose}
              aria-label="Close notifications"
              className="text-gray-400 hover:text-gray-600 focus:outline-none"
            >
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <line x1="18" y1="6" x2="6" y2="18" />
                <line x1="6" y1="6" x2="18" y2="18" />
              </svg>
            </button>
          </div>
        </div>

        {/* List */}
        <div className="flex-1 overflow-y-auto">
          {recent.length === 0 ? (
            <div className="flex flex-col items-center justify-center h-full text-center px-6 py-12">
              <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5" className="text-gray-300 mb-3">
                <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
                <path d="M13.73 21a2 2 0 0 1-3.46 0" />
              </svg>
              <p className="text-sm text-gray-500">No notifications yet</p>
              <p className="text-xs text-gray-400 mt-1">
                We'll let you know when something arrives.
              </p>
            </div>
          ) : (
            recent.map((n) => (
              <NotificationItem
                key={n.id}
                notification={n}
                onMarkAsRead={handleMarkAsRead}
              />
            ))
          )}
        </div>

        {/* Footer */}
        <div className="border-t border-gray-200 px-4 py-3">
          <Link
            href="/dashboard/notifications"
            onClick={onClose}
            className="block text-center text-sm text-blue-600 hover:text-blue-800 font-medium"
          >
            View all notifications
          </Link>
        </div>
      </div>
    </>
  );
};

export default NotificationSheet;
