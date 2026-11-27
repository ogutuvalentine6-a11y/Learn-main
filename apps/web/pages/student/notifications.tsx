import { useEffect, useState } from "react";
import Head from "next/head";
import { apiFetch, API_BASE_URL } from "@/lib/api";

type Notification = {
  id: number | string;
  title: string;
  body?: string | null;
  message?: string | null;
  kind?: string | null;
  link?: string | null;
  is_read?: boolean;
  read?: boolean;
  created_at?: string;
  createdAt?: string;
};

export default function NotificationsPage() {
  const [items, setItems] = useState<Notification[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filter, setFilter] = useState<"all" | "unread">("all");

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const raw = await apiFetch<any>("/api/notifications");
      const list = Array.isArray(raw) ? raw : (raw?.items ?? raw?.data ?? []);
      setItems(list);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function markRead(n: Notification) {
    if (n.is_read || n.read) return;
    try {
      await apiFetch(`/api/notifications/${n.id}/read`, { method: "POST" });
    } catch {
      // endpoint may differ (PUT / PATCH). Try alternates.
      try {
        await apiFetch(`/api/notifications/${n.id}/read`, { method: "PUT" });
      } catch {
        try {
          await apiFetch(`/api/notifications/${n.id}`, {
            method: "PATCH",
            body: JSON.stringify({ is_read: true }),
          });
        } catch {
          /* silent — will show stale badge */
        }
      }
    }
    setItems((arr) => arr.map((x) => (x.id === n.id ? { ...x, is_read: true, read: true } : x)));
  }

  async function markAllRead() {
    const unread = items.filter((n) => !n.is_read && !n.read);
    for (const n of unread) {
      await markRead(n);
    }
  }

  const visible = filter === "all"
    ? items
    : items.filter((n) => !n.is_read && !n.read);
  const unreadCount = items.filter((n) => !n.is_read && !n.read).length;

  return (
    <>
      <Head><title>Notifications · Learn</title></Head>
      <div className="min-h-screen bg-slate-50">
        <div className="max-w-3xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-2xl font-semibold">Notifications</h1>
              <p className="text-sm text-slate-500">
                {unreadCount > 0 ? `${unreadCount} unread` : "All caught up"}
              </p>
            </div>
            <div className="flex gap-2">
              <button onClick={load} disabled={loading}
                className="text-sm px-3 py-1.5 border rounded hover:bg-slate-100 disabled:opacity-50">
                {loading ? "Loading…" : "Refresh"}
              </button>
              <button onClick={markAllRead} disabled={unreadCount === 0}
                className="text-sm px-3 py-1.5 bg-blue-600 text-white rounded hover:bg-blue-700 disabled:opacity-50">
                Mark all read
              </button>
            </div>
          </div>

          <div className="flex gap-2 mb-4">
            <button onClick={() => setFilter("all")}
              className={`text-sm px-3 py-1 rounded border ${filter === "all" ? "bg-slate-900 text-white" : "bg-white"}`}>
              All ({items.length})
            </button>
            <button onClick={() => setFilter("unread")}
              className={`text-sm px-3 py-1 rounded border ${filter === "unread" ? "bg-slate-900 text-white" : "bg-white"}`}>
              Unread ({unreadCount})
            </button>
          </div>

          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded">
              {error}
            </div>
          )}

          {!loading && visible.length === 0 && !error && (
            <div className="text-center text-slate-500 py-12 border-2 border-dashed rounded-lg">
              {filter === "unread" ? "No unread notifications." : "No notifications yet."}
            </div>
          )}

          <ul className="space-y-2">
            {visible.map((n) => {
              const isRead = n.is_read || n.read;
              const ts = n.created_at || n.createdAt;
              const text = n.body || n.message || "";
              return (
                <li key={n.id}
                  className={`bg-white border rounded-lg p-4 flex items-start justify-between gap-3 ${
                    isRead ? "" : "border-l-4 border-l-blue-500"
                  }`}>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2">
                      <h3 className={`${isRead ? "font-medium" : "font-semibold"} text-slate-900`}>
                        {n.title}
                      </h3>
                      {n.kind && (
                        <span className="text-[10px] uppercase px-1.5 py-0.5 bg-slate-100 rounded text-slate-600">
                          {n.kind}
                        </span>
                      )}
                    </div>
                    {text && <p className="text-sm text-slate-600 mt-1 whitespace-pre-wrap">{text}</p>}
                    {ts && (
                      <p className="text-xs text-slate-400 mt-1">
                        {new Date(ts).toLocaleString()}
                      </p>
                    )}
                    {n.link && (
                      <a href={n.link} className="text-sm text-blue-600 mt-1 inline-block hover:underline">
                        Open →
                      </a>
                    )}
                  </div>
                  {!isRead && (
                    <button onClick={() => markRead(n)}
                      className="text-xs px-2 py-1 border rounded hover:bg-slate-100">
                      Mark read
                    </button>
                  )}
                </li>
              );
            })}
          </ul>

          <p className="text-xs text-slate-400 mt-6">
            Backend: <code className="bg-slate-100 px-1 rounded">{API_BASE_URL}</code>{" "}
            · Endpoints: <code className="bg-slate-100 px-1 rounded">GET /api/notifications</code>,{" "}
            <code className="bg-slate-100 px-1 rounded">POST /api/notifications/:id/read</code>
          </p>
        </div>
      </div>
    </>
  );
}
