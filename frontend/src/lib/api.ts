import { authClient } from "./auth";

const API_BASE = "https://finnest-api-s6mv.onrender.com";

export async function apiRequest(path: string, init: RequestInit = {}) {
  const tokenResult = await authClient.token();
  const token = tokenResult.data?.token;
  if (!token) throw new Error("Your session expired. Sign in again.");
  const response = await fetch(API_BASE + path, {
    ...init,
    headers: {
      Authorization: `Bearer ${token}`,
      "Content-Type": "application/json",
      ...(init.headers || {}),
    },
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof data.detail === "string" ? data.detail : "Request failed";
    throw new Error(`${response.status}: ${detail}`);
  }
  return data;
}
