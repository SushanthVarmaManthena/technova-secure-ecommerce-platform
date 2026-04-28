const normalized = (value: string | undefined): string => (value || "").trim();

export const getPublicApiUrl = (): string => {
  const envUrl = normalized(process.env.NEXT_PUBLIC_API_URL);
  if (envUrl) return envUrl.replace(/\/+$/, "");

  if (typeof window !== "undefined") {
    return `${window.location.origin}/api/v1`;
  }

  return "/api/v1";
};

export const getPublicWsUrl = (): string => {
  const envUrl = normalized(process.env.NEXT_PUBLIC_WS_URL);
  if (envUrl) {
    let resolved = envUrl.replace(/\/+$/, "");
    if (typeof window !== "undefined" && window.location.protocol === "https:") {
      resolved = resolved.replace(/^ws:\/\//i, "wss://");
    }
    return resolved;
  }

  if (typeof window !== "undefined") {
    const wsProtocol = window.location.protocol === "https:" ? "wss:" : "ws:";
    return `${wsProtocol}//${window.location.host}`;
  }

  return "";
};
