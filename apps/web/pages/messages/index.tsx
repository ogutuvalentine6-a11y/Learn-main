import { useEffect, useState } from "react";
import Head from "next/head";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

interface Conversation {
  id: number | string;
  title?: string | null;
  is_group?: boolean;
  members?: number[];
  last_message?: string | null;
  updated_at?: string | null;
}

interface Me { id?: number | string; role?: string; full_name?: string }

export default function MessagesListPage() {
  const [me, setMe] = useState<Me | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showNew, setShowNew] = useState(false);
  const [newMemberIds, setNewMemberIds] = useState("");
  const [newTitle, setNewTitle] = useState("");

  useEffect(() => {
    (async () => {
      try {
        const r = await fetch(`${API}/api/auth/me`, { credentials: "include" });
        if (!r.ok) throw new Error("Not logged in");
        setMe(await r.json());

        const cr = await fetch(`${API}/api/conversations`, { credentials: "include" });
        if (!cr.ok) throw new Error("Failed to load conversations");
        const data = await cr.json();
        setConversations(Array.isArray(data) ? data : data?.items ?? data?.data ?? []);
      } catch (e: any) {
        setError(e.message);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  async function createConversation() {
    if (!newMemberIds.trim()) return;
    const ids = newMemberIds.split(",").map((s) => parseInt(s.trim(), 10)).filter(Boolean);
    if (!ids.length) return;
    try {
      const r = await fetch(`${API}/api/conversations`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: newTitle.trim() || null, member_ids: ids, is_group: ids.length > 1 }),
      });
      if (!r.ok) throw new Error(await r.text());
      const conv = await r.json();
      setConversations((c) => [conv, ...c]);
      setShowNew(false);
      setNewMemberIds(""); setNewTitle("");
    } catch (e: any) {
      setError(e.message);
    }
  }

  const canMessage = me?.role === "student" || me?.role === "staff";

  return (
    <>
      <Head><title>Messages · Learn</title></Head>
      <div className="min-h-screen bg-slate-50 pb-20">
        <div className="max-w-3xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-2xl font-semibold">Messages</h1>
              <p className="text-sm text-slate-500">
                {canMessage ? "Direct messages between students and staff" : "Read-only view (admin moderation)"}
              </p>
            </div>
            {canMessage && (
              <button onClick={() => setShowNew((v) => !v)}
                className="bg-blue-600 text-white text-sm px-3 py-1.5 rounded hover:bg-blue-700">
                + New
              </button>
            )}
          </div>

          {error && <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded">{error}</div>}

          {showNew && canMessage && (
            <div className="mb-6 bg-white border rounded-lg p-4 space-y-2">
              <h2 className="text-sm font-semibold">Start a conversation</h2>
              <input value={newTitle} onChange={(e) => setNewTitle(e.target.value)}
                placeholder="Title (optional)" className="w-full border rounded px-3 py-2 text-sm" />
              <input value={newMemberIds} onChange={(e) => setNewMemberIds(e.target.value)}
                placeholder="Member IDs (e.g. 2,5,8)" className="w-full border rounded px-3 py-2 text-sm" />
              <button onClick={createConversation}
                className="bg-blue-600 text-white text-sm px-3 py-1.5 rounded">Create</button>
            </div>
          )}

          {loading && <p className="text-slate-500 text-sm">Loading…</p>}
          {!loading && conversations.length === 0 && !error && (
            <div className="text-center text-slate-500 py-12 border-2 border-dashed rounded-lg">
              No conversations yet
            </div>
          )}

          <ul className="space-y-2">
            {conversations.map((c) => (
              <li key={c.id}>
                <Link href={`/messages/${c.id}`}
                  className="block bg-white border rounded-lg p-4 hover:border-blue-400 hover:shadow transition">
                  <div className="flex items-center justify-between">
                    <h3 className="font-medium">{c.title || `Conversation #${c.id}`}</h3>
                    {c.is_group && <span className="text-[10px] uppercase bg-slate-100 px-2 py-0.5 rounded">group</span>}
                  </div>
                  {c.last_message && <p className="text-sm text-slate-600 mt-1 line-clamp-1">{c.last_message}</p>}
                </Link>
              </li>
            ))}
          </ul>
        </div>
      </div>
    </>
  );
}
