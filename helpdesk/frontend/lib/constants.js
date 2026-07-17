export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "/proxy-api/v1";

export const ACCESS_TOKEN_KEY = "v2.access_token";
export const USER_KEY = "v2.user";
export const PERMISSIONS_KEY = "v2.permissions";
