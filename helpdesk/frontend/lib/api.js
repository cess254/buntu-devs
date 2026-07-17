import { API_BASE_URL } from "@/lib/constants";
import {
  clearSession,
  getAccessToken,
  setAccessToken,
  setPermissions,
  setUser
} from "@/lib/session";

function makeUrl(path) {
  const normalizedPath = path.startsWith("/") ? path : `/${path}`;
  return `${API_BASE_URL}${normalizedPath}`;
}

function networkErrorMessage() {
  if (String(API_BASE_URL).startsWith("http")) {
    return `Network request failed. Verify the API server is running and reachable at ${API_BASE_URL}.`;
  }
  return "Network request failed. Verify the backend server is running and Next.js proxy is configured.";
}

async function parseJson(response) {
  try {
    return await response.json();
  } catch {
    return null;
  }
}

function getError(payload, status) {
  const fallback = status >= 500 ? "Server error." : "Request failed.";
  if (payload?.error?.message) {
    return payload.error.message;
  }
  return fallback;
}

export async function refreshAccessToken() {
  let response;
  try {
    response = await fetch(makeUrl("/auth/refresh/"), {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json"
      }
    });
  } catch {
    clearSession();
    throw new Error(networkErrorMessage());
  }
  const payload = await parseJson(response);
  if (!response.ok) {
    clearSession();
    throw new Error(getError(payload, response.status));
  }
  const accessToken = payload?.data?.access_token || "";
  if (!accessToken) {
    clearSession();
    throw new Error("Refresh response missing access token.");
  }
  setAccessToken(accessToken);
  return accessToken;
}

export async function apiRequest(path, options = {}) {
  const {
    method = "GET",
    body = null,
    withAuth = true,
    retryOnUnauthorized = true,
    tokenOverride = ""
  } = options;

  const token = withAuth ? tokenOverride || getAccessToken() : "";
  const headers = {
    "Content-Type": "application/json"
  };

  if (withAuth && token) {
    headers.Authorization = `Bearer ${token}`;
  }

  let response;
  try {
    response = await fetch(makeUrl(path), {
      method,
      credentials: "include",
      cache: "no-store",
      headers,
      body: body ? JSON.stringify(body) : undefined
    });
  } catch {
    throw new Error(networkErrorMessage());
  }

  if (response.status === 401 && withAuth && retryOnUnauthorized) {
    const refreshedToken = await refreshAccessToken();
    return apiRequest(path, {
      ...options,
      retryOnUnauthorized: false,
      tokenOverride: refreshedToken
    });
  }

  const payload = await parseJson(response);
  if (!response.ok) {
    throw new Error(getError(payload, response.status));
  }

  return payload?.data ?? {};
}

export async function login(email, password) {
  let response;
  try {
    response = await fetch(makeUrl("/auth/login/"), {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ email, password })
    });
  } catch {
    throw new Error(networkErrorMessage());
  }
  const payload = await parseJson(response);
  if (!response.ok) {
    throw new Error(getError(payload, response.status));
  }
  const data = payload?.data || {};
  const accessToken = data.access_token || "";
  if (!accessToken) {
    throw new Error("Login response missing access token.");
  }
  setAccessToken(accessToken);
  setUser(data.user || null);
  return data;
}

export async function logout() {
  try {
    await fetch(makeUrl("/auth/logout/"), {
      method: "POST",
      credentials: "include",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({})
    });
  } finally {
    clearSession();
  }
}

export async function loadPermissions() {
  const data = await apiRequest("/permissions/");
  const permissions = Array.isArray(data.user_permissions) ? data.user_permissions : [];
  setPermissions(permissions);
  return permissions;
}
