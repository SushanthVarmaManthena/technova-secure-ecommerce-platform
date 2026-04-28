"use client";

import { useEffect, useState, useCallback } from "react";
import { useDispatch } from "react-redux";
import { useAuth } from "@/app/context/AuthContext";
import { useAppSelector } from "@/redux/store";
import {
  setNotifications,
  setLoading,
  setError,
  markAsReadOptimistic,
  revertMarkAsRead,
  markAllAsReadOptimistic,
  revertMarkAllAsRead,
} from "@/redux/features/notification-slice";
import { notificationService } from "@/services/notificationService";
import NotificationItem from "@/components/Notifications/NotificationItem";
import type { Notification } from "@/types/notification";

export default function NotificationsPage() {
  const dispatch = useDispatch();
  const { user, loading: authLoading } = useAuth();
  const { notifications, loading, error } = useAppSelector(
    (state) => state.notificationReducer
  );

  const [page, setPage] = useState(1);
  const [totalCount, setTotalCount] = useState(0);
  const [hasNext, setHasNext] = useState(false);
  const [hasPrev, setHasPrev] = useState(false);

  const PAGE_SIZE = 20;

  const fetchPage = useCallback(
    async (p: number) => {
      dispatch(setLoading(true));
      try {
        const data = await notificationService.getNotifications(p);
        dispatch(setNotifications(data.results));
        setTotalCount(data.count);
        setHasNext(!!data.next);
        setHasPrev(!!data.previous);
      } catch {
        dispatch(setError("Failed to load notifications."));
      } finally {
        dispatch(setLoading(false));
      }
    },
    [dispatch]
  );

  // Auth guard
  useEffect(() => {
    if (!authLoading && !user) {
      window.location.href = "/signin";
    }
  }, [authLoading, user]);

  useEffect(() => {
    if (user) fetchPage(page);
  }, [user, page, fetchPage]);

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

  const unreadCount = notifications.filter((n: Notification) => !n.is_read).length;
  const totalPages = Math.ceil(totalCount / PAGE_SIZE);

  if (authLoading) {
    return (
      <div className="flex items-center justify-center min-h-[400px]">
        <div className="animate-spin rounded-full h-10 w-10 border-b-2 border-blue" />
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto">
      {/* Page header */}
      <div className="flex items-center justify-between mb-6">
        <div>
          <h1 className="text-2xl font-bold text-dark">Notifications</h1>
          {totalCount > 0 && (
            <p className="text-sm text-gray-500 mt-0.5">
              {totalCount} total{unreadCount > 0 ? `, ${unreadCount} unread` : ""}
            </p>
          )}
        </div>
        {unreadCount > 0 && (
          <button
            onClick={handleMarkAllAsRead}
            className="text-sm text-blue-600 hover:text-blue-800 font-medium focus:outline-none"
          >
            Mark all as read
          </button>
        )}
      </div>

      {/* Error */}
      {error && (
        <div className="mb-4 px-4 py-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Loading */}
      {loading ? (
        <div className="flex items-center justify-center py-16">
          <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-blue" />
        </div>
      ) : notifications.length === 0 ? (
        /* Empty state */
        <div className="flex flex-col items-center justify-center py-20 text-center bg-white rounded-xl border border-gray-200">
          <svg
            width="48"
            height="48"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="1.5"
            className="text-gray-300 mb-4"
          >
            <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9" />
            <path d="M13.73 21a2 2 0 0 1-3.46 0" />
          </svg>
          <p className="text-gray-600 font-medium">No notifications yet</p>
          <p className="text-sm text-gray-400 mt-1">
            We'll notify you about orders, promotions, and more.
          </p>
        </div>
      ) : (
        /* Notification list */
        <div className="bg-white rounded-xl border border-gray-200 overflow-hidden">
          {notifications.map((n: Notification) => (
            <NotificationItem
              key={n.id}
              notification={n}
              onMarkAsRead={handleMarkAsRead}
            />
          ))}
        </div>
      )}

      {/* Pagination */}
      {totalPages > 1 && (
        <div className="flex items-center justify-between mt-6">
          <button
            onClick={() => setPage((p) => p - 1)}
            disabled={!hasPrev}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Previous
          </button>
          <span className="text-sm text-gray-500">
            Page {page} of {totalPages}
          </span>
          <button
            onClick={() => setPage((p) => p + 1)}
            disabled={!hasNext}
            className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-40 disabled:cursor-not-allowed"
          >
            Next
          </button>
        </div>
      )}
    </div>
  );
}
