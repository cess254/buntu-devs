import { ACCESS_TOKEN_KEY, PERMISSIONS_KEY, USER_KEY } from "@/lib/constants";

function canUseStorage() {
  return typeof window !== "undefined" && window.localStorage;
}

export function getAccessToken() {
  if (!canUseStorage()) {
    return "";
  }
  return localStorage.getItem(ACCESS_TOKEN_KEY) || "";
}

export function setAccessToken(token) {
  if (!canUseStorage()) {
    return;
  }
  if (token) {
    localStorage.setItem(ACCESS_TOKEN_KEY, token);
    return;
  }
  localStorage.removeItem(ACCESS_TOKEN_KEY);
}

export function getUser() {
  if (!canUseStorage()) {
    return null;
  }
  const raw = localStorage.getItem(USER_KEY);
  if (!raw) {
    return null;
  }
  try {
    return JSON.parse(raw);
  } catch {
    return null;
  }
}

export function setUser(user) {
  if (!canUseStorage()) {
    return;
  }
  if (user) {
    localStorage.setItem(USER_KEY, JSON.stringify(user));
    return;
  }
  localStorage.removeItem(USER_KEY);
}

export function getPermissions() {
  if (!canUseStorage()) {
    return [];
  }
  const raw = localStorage.getItem(PERMISSIONS_KEY);
  if (!raw) {
    return [];
  }
  try {
    const parsed = JSON.parse(raw);
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

export function setPermissions(permissions) {
  if (!canUseStorage()) {
    return;
  }
  if (Array.isArray(permissions)) {
    localStorage.setItem(PERMISSIONS_KEY, JSON.stringify(permissions));
    return;
  }
  localStorage.removeItem(PERMISSIONS_KEY);
}

export function clearSession() {
  if (!canUseStorage()) {
    return;
  }
  localStorage.removeItem(ACCESS_TOKEN_KEY);
  localStorage.removeItem(USER_KEY);
  localStorage.removeItem(PERMISSIONS_KEY);
}
