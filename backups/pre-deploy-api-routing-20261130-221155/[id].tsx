import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/router";
import Head from "next/head";
import Link from "next/link";

const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

interface Message {
  id: number | string;
  sender_id: number | string;
  body: string;
  created_at?: string;
}

interface Me { id?: number | string; role?: string; full_name?: string }

export default function ChatPage() {
  const router = useRouter();
  const { id } = router.query as { id?: string };
  const [me, setMe] = useState<Me | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [sending, setSending] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);

  const canMessage = me?.role === "student" || me?.role === "staff";

  useEffect(() => {
    (async () => {
      try {
        const mr = await fetch(`${API}/api/auth/me`, { credentials: "include" });
        if (!mr.ok) throw new Error("Not logged in");
        setMe(await mr.json());
      } catch (e: any) {
        setError(e.message);
      }
    })();
  }, []);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    fetch(`${API}/api/conversations/${id}/messages`, { credentials: "include" })
      .then((r) => (r.ok ? r.json() : Promise.reject(new Error("Failed to load messages"))))
      .then((d) => setMessages(Array.isArray(d) ? d : d?.items ?? d?.data ?? []))
      .catch((e: any) => setError(e.message))
      .finally(() => setLoading(false));
  }, [id]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  async function send(e: React.FormEvent) {
    e.preventDefault();
    if (!input.trim() || !canMessage) return;
    setSending(true);
    const body = input.trim();
    setInput("");
    try {
      const r = await fetch(`${API}/api/conversations/${id}/messages`, {
        method: "POST",
        credentials: "include",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ body }),
      });
      if (!r.ok) throw new Error(await r.text());
      const msg = await r.json();
      setMessages((m) => [...m, msg]);
    } catch (e: any) {
      setError(e.message);
      setInput(body);
    } finally {
      setSending(false);
    }
  }

  return (
    <>
      <Head><title>Chat · Learn</title></Head>
      <div className="min-h-screen bg-slate-50 pb-20">
        <div className="max-w-3xl mx-auto px-4 py-6">
          <div className="flex items-center justify-between mb-4">
            <Link href="/messages" className="text-sm text-blue-600 hover:underline">← All messages</Link>
            <span className="text-xs text-slate-500">Conversation #{id}</span>
          </div>

          {error && <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded">{error}</div>}

          <div className="bg-white border rounded-xl flex flex-col h-[70vh]">
            <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-2">
              {loading && <p className="text-sm text-slate-500">Loading…</p>}
              {!loading && messages.length === 0 && (
                <p className="text-sm text-slate-500 text-center py-8">No messages yet — say hello</p>
              )}
              {messages.map((m) => {
                const mine = String(m.sender_id) === String(me?.id);
                return (
                  <div key={m.id} className={`flex ${mine ? "justify-end" : "justify-start"}`}>
                    <div className={`max-w-[75%] rounded-2xl px-3 py-2 text-sm ${
                      mine ? "bg-blue-600 text-white" : "bg-slate-100 text-slate-900"
                    }`}>
                      {!mine && <div className="text-[10px] opacity-60 mb-0.5">user #{m.sender_id}</div>}
                      <div className="whitespace-pre-wrap">{m.body}</div>
                    </div>
                  </div>
                );
              })}
            </div>

            <form onSubmit={send} className="border-t p-3 flex gap-2">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder={canMessage ? "Type a message…" : "Read-only (admin)"}
                disabled={!canMessage || sending}
                className="flex-1 border rounded px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-slate-100"
              />
              <button type="submit" disabled={!canMessage || sending || !input.trim()}
                className="bg-blue-600 text-white text-sm px-4 py-2 rounded disabled:opacity-50">
                {sending ? "…" : "Send"}
              </button>
            </form>
          </div>

          {!canMessage && (
            <p className="text-xs text-amber-700 bg-amber-50 border border-amber-200 rounded p-2 mt-3">
              You are viewing as <b>{me?.role || "guest"}</b>. Only students and staff can send messages. Admins are read-only.
            </p>
          )}
        </div>
      </div>
    </>
  );
}
