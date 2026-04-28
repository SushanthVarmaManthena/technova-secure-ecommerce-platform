import axios from "axios";
import { getPublicApiUrl } from "@/lib/env";

const AUTH_REFRESH_BLOCK_KEY = "auth_refresh_blocked";
const AUTH_REDIRECTED_KEY = "auth_redirected";

let isAuthRedirecting = false;
let refreshPromise: Promise<void> | null = null;
let refreshFailed = false;
let lastNetworkToastAt = 0;
const NETWORK_TOAST_COOLDOWN_MS = 15000;

const isRefreshBlocked = () => {
    if (refreshFailed) return true;
    if (typeof window === "undefined") return false;
    return window.sessionStorage.getItem(AUTH_REFRESH_BLOCK_KEY) === "1";
};

const blockRefresh = () => {
    refreshFailed = true;
    if (typeof window !== "undefined") {
        window.sessionStorage.setItem(AUTH_REFRESH_BLOCK_KEY, "1");
    }
};

const isAuthRoute = () => {
    if (typeof window === "undefined") return false;
    const path = window.location.pathname;
    return (
        path.startsWith("/signin") ||
        path.startsWith("/signup") ||
        path.startsWith("/forgot-password") ||
        path.startsWith("/reset-password")
    );
};

const shouldRedirectToAuth = () => {
    if (typeof window === "undefined") return false;
    const path = window.location.pathname;
    return path.startsWith("/dashboard") || path.startsWith("/admin");
};

const hasRedirectedToAuth = () => {
    if (typeof window === "undefined") return false;
    return window.sessionStorage.getItem(AUTH_REDIRECTED_KEY) === "1";
};

const markRedirectedToAuth = () => {
    if (typeof window !== "undefined") {
        window.sessionStorage.setItem(AUTH_REDIRECTED_KEY, "1");
    }
};

const maybeShowNetworkToast = async (message: string) => {
    if (typeof window === "undefined") return;
    const now = Date.now();
    if (now - lastNetworkToastAt < NETWORK_TOAST_COOLDOWN_MS) return;
    lastNetworkToastAt = now;
    const { default: toast } = await import("react-hot-toast");
    toast.error(message);
};

const apiClient = axios.create({
    baseURL: getPublicApiUrl(),
    withCredentials: true, // Crucial for HttpOnly cookies
    timeout: 10000, // 10 seconds to prevent build hangs
    headers: {
        "Content-Type": "application/json",
    },
});

// Request Interceptor: No need to manually attach tokens from localStorage
// Tokens are automatically sent via httpOnly cookies
apiClient.interceptors.request.use(
    (config) => {
        return config;
    },
    (error) => {
        return Promise.reject(error);
    }
);

// Response Interceptor: Handle token refresh via cookies
apiClient.interceptors.response.use(
    (response) => {
        return response;
    },
    async (error) => {
        const originalRequest = error.config;

        // If 401 and not already retrying, and not a refresh request
        if (
            error.response?.status === 401 &&
            originalRequest &&
            !originalRequest._retry &&
            !originalRequest.url?.includes('/auth/token/refresh/')
        ) {
            originalRequest._retry = true;

            try {
                if (isRefreshBlocked() || isAuthRoute()) {
                    throw error;
                }

                if (!refreshPromise) {
                    // Attempt to refresh the token once (single-flight).
                    // The refresh token is in an HttpOnly cookie, so we just hit the refresh endpoint.
                    refreshPromise = apiClient
                        .post("/auth/token/refresh/", {}, { withCredentials: true })
                        .then(() => {})
                        .catch((refreshError) => {
                            blockRefresh();
                            throw refreshError;
                        })
                        .finally(() => {
                            refreshPromise = null;
                        });
                }

                await refreshPromise;

                // Retry the original request
                return apiClient(originalRequest);
            } catch (refreshError) {
                // If refresh fails, redirect to signin or handle session expiry
                // You can dispatch a logout action here if using state management
                if (
                    typeof window !== 'undefined' &&
                    !isAuthRedirecting &&
                    !isAuthRoute() &&
                    !hasRedirectedToAuth() &&
                    ((refreshError as any)?.response?.status === 401 ||
                        (refreshError as any)?.response?.status === 403)
                ) {
                    isAuthRedirecting = true;
                    if (!refreshFailed) {
                        try {
                            await axios.post(
                                `${apiClient.defaults.baseURL}/auth/logout/`,
                                {},
                                { withCredentials: true }
                            );
                        } catch {
                            // Best-effort logout; ignore failures here.
                        }
                    }
                    // Clear any client-side state
                    if (shouldRedirectToAuth()) {
                        markRedirectedToAuth();
                        window.location.href = '/signin?session_expired=true';
                    }
                }
                return Promise.reject(error);
            }
        }

        if (!error.response) {
            await maybeShowNetworkToast("Network error. Please check your connection.");
        }

        return Promise.reject(error);
    }
);

export default apiClient;
