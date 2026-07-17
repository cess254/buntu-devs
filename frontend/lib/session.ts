export type SessionUser = {
  id: number;
  email: string;
  role: string;
  organization_id: number;
};

const ACCESS_KEY = "access_token";
const USER_KEY = "session_user";

function hasWindow() {
  return typeof window !== "undefined";
}

export function setSession(accessToken: string, user: SessionUser) {
  if (!hasWindow()) {
    return;
  }
  window.localStorage.setItem(ACCESS_KEY, accessToken);
  window.localStorage.setItem(USER_KEY, JSON.stringify(user));
}

export function getAccessToken() {
  if (!hasWindow()) {
    return "";
  }
  return window.localStorage.getItem(ACCESS_KEY) || "";
}

export function getSessionUser(): SessionUser | null {
  if (!hasWindow()) {
    return null;
  }

  const raw = window.localStorage.getItem(USER_KEY);
  if (!raw) {
    return null;
  }

  try {
    return JSON.parse(raw) as SessionUser;
  } catch {
    return null;
  }
}

export function clearSession() {
  if (!hasWindow()) {
    return;
  }
  window.localStorage.removeItem(ACCESS_KEY);
  window.localStorage.removeItem(USER_KEY);
}
