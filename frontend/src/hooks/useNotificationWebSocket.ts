"use client";
import { useEffect, useRef, useCallback, useState } from "react";
import { useDispatch } from "react-redux";
import { addNotification } from "@/redux/features/notification-slice";
import type { Notification } from "@/types/notification";
import apiClient from "@/lib/api-client";
import { getPublicWsUrl } from "@/lib/env";

const RETRY_DELAYS = [1000, 2000, 4000, 8000, 16000]; // ms, max 5 retries
const WS_BASE_URL = getPublicWsUrl();

interface UseNotificationWebSocketOptions {
  enabled: boolean; // pass `!!user` from the caller
}

export function useNotificationWebSocket({ enabled }: UseNotificationWebSocketOptions) {
  const dispatch = useDispatch();
  const wsRef = useRef<WebSocket | null>(null);
  const retryCountRef = useRef(0);
  const retryTimerRef = useRef<ReturnType<typeof setTimeout> | null>(null);
  const intentionalCloseRef = useRef(false);
  const wsTokenRef = useRef<string | null>(null); // Ref for token to avoid stale closures
  const [wsToken, setWsToken] = useState<string | null>(null);

  const clearRetryTimer = () => {
    if (retryTimerRef.current !== null) {
      clearTimeout(retryTimerRef.current);
      retryTimerRef.current = null;
    }
  };

  // Fetch WebSocket token when enabled
  useEffect(() => {
    if (!enabled) {
      setWsToken(null);
      wsTokenRef.current = null;
      return;
    }

    const fetchWsToken = async () => {
      try {
        const response = await apiClient.get("/auth/ws-token/");
        const token = response.data.token;
        setWsToken(token);
        wsTokenRef.current = token;
      } catch (error) {
        console.error("Failed to get WebSocket token:", error);
      }
    };

    fetchWsToken();
  }, [enabled]);

  const connect = useCallback(() => {
    if (wsRef.current) {
      wsRef.current.close();
    }

    // Wait for token before connecting
    const token = wsTokenRef.current;
    if (!token) {
      return;
    }

    const ws = new WebSocket(`${WS_BASE_URL}/ws/notifications/?token=${encodeURIComponent(token)}`);
    wsRef.current = ws;

    ws.onopen = () => {
      retryCountRef.current = 0;
      console.log("WebSocket connected");
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);

        if (data.type === "ping") {
          ws.send(JSON.stringify({ type: "pong" }));
          return;
        }

        // Treat any other message as a new notification
        if (data.id && data.title) {
          dispatch(addNotification(data as Notification));
        }
      } catch {
        // ignore malformed messages
      }
    };

    ws.onclose = (event) => {
      if (intentionalCloseRef.current) return;

      const attempt = retryCountRef.current;
      if (attempt < RETRY_DELAYS.length) {
        retryCountRef.current += 1;
        retryTimerRef.current = setTimeout(() => {
          connect();
        }, RETRY_DELAYS[attempt]);
      }
      console.warn(`WebSocket closed (code: ${event.code}). Attempting to reconnect in ${RETRY_DELAYS[attempt] / 1000}s...`);
      // After max retries, stop silently — last known state is preserved in Redux
    };

    ws.onerror = () => {
      // onclose will fire after onerror, so reconnect logic is handled there
    };
  }, [dispatch]);

  useEffect(() => {
    if (!enabled || !wsToken) {
      // User logged out or no token — close intentionally
      intentionalCloseRef.current = true;
      clearRetryTimer();
      wsRef.current?.close();
      wsRef.current = null;
      return;
    }

    intentionalCloseRef.current = false;
    retryCountRef.current = 0;
    connect();

    return () => {
      intentionalCloseRef.current = true;
      clearRetryTimer();
      wsRef.current?.close();
      wsRef.current = null;
    };
  }, [enabled, wsToken, connect]);
}
