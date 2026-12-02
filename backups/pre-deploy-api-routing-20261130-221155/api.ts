/**
 * Minimal API helper for new pages.
 * Does not touch existing lib/auth.ts, lib/mongodb.ts, etc.
 * Base URL comes from NEXT_PUBLIC_API_BASE_URL (.env.local) with localhost fallback.
 */
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export async function apiFetch<T = unknown>(
  path: string,
  init: RequestInit = {}
): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");

  // Reuse existing session cookie if present
  if (typeof document !== "undefined") {
    const cookie = document.cookie;
    if (cookie) headers.set("Cookie", cookie);
  }

  const res = await fetch(`${API_BASE_URL}${path}`, { ...init, headers });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}${text ? " — " + text.slice(0, 200) : ""}`);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}
