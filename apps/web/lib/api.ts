/**
 * Minimal API helper for new pages.
 * Does not touch existing lib/auth.ts, lib/mongodb.ts, etc.
 * Base URL uses same-origin requests by default; local overrides remain supported.
 */
export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL || "";

export async function apiFetch<T = unknown>(
  path: string,
  init: RequestInit = {}
): Promise<T> {
  const headers = new Headers(init.headers);
  headers.set("Content-Type", "application/json");

  // Browser JavaScript cannot set the Cookie header directly.
  // Let the browser send the HTTP-only session cookie.
  const res = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers,
    credentials: init.credentials ?? "include",
  });
  if (!res.ok) {
    const text = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}${text ? " — " + text.slice(0, 200) : ""}`);
  }
  if (res.status === 204) return undefined as T;
  return (await res.json()) as T;
}
