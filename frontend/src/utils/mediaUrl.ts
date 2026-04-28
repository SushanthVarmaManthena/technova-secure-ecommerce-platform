import { getPublicApiUrl } from "@/lib/env";

const API_BASE_URL = getPublicApiUrl();

const getApiOrigin = (): string => {
  if (API_BASE_URL.startsWith("/")) {
    if (typeof window !== "undefined") return window.location.origin;
    return "";
  }

  try {
    return new URL(API_BASE_URL).origin;
  } catch {
    return "";
  }
};

const API_ORIGIN = getApiOrigin();

export const toAbsoluteMediaUrl = (value: string | null | undefined): string | null => {
  if (!value) return null;

  const url = value.trim();
  if (!url) return null;

  if (/^https?:\/\//i.test(url)) return url;
  if (url.startsWith("//")) return `http:${url}`;
  if (url.startsWith("/")) return API_ORIGIN ? `${API_ORIGIN}${url}` : url;
  return API_ORIGIN ? `${API_ORIGIN}/${url.replace(/^\/+/, "")}` : `/${url.replace(/^\/+/, "")}`;
};
