import { useEffect, useRef, useState, useCallback } from "react";
import dynamic from "next/dynamic";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import rehypeKatex from "rehype-katex";
import rehypeHighlight from "rehype-highlight";

const ReactMarkdown = dynamic(() => import("react-markdown"), { ssr: false });

const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";
const K_MSGS = "learn_ai_messages";
const K_SESS = "learn_ai_session";
const K_OPEN = "learn_ai_open";

interface Msg {
  id: string;
  role: "user" | "assistant";
  content: string;
  ts: number;
  streaming?: boolean;
}

const uid = () => Date.now().toString(36) + Math.random().toString(36).slice(2, 8);

export function PublicAIAssistant() {
  const [open, setOpen] = useState(false);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [provider, setProvider] = useState("");
  const [quota, setQuota] = useState<any>(null);
  const [error, setError] = useState<string | null>(null);
  const [session, setSession] = useState("");
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    try {
      const saved = localStorage.getItem(K_MSGS);
      if (saved) setMessages(JSON.parse(saved));
      const sess = localStorage.getItem(K_SESS);
      if (sess) setSession(sess);
      if (localStorage.getItem(K_OPEN) === "1") setOpen(true);
    } catch {}
  }, []);

  useEffect(() => {
    try { localStorage.setItem(K_MSGS, JSON.stringify(messages.slice(-40))); } catch {}
  }, [messages]);

  useEffect(() => {
    try { localStorage.setItem(K_OPEN, open ? "1" : "0"); } catch {}
    if (open) setTimeout(() => inputRef.current?.focus(), 100);
  }, [open]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  const send = useCallback(
    async (opts?: { regenerate?: boolean; text?: string }) => {
      let history = messages;
      if (opts?.regenerate && messages.length >= 1) {
        history = messages.slice(0, -1);
      }
      const text = (opts?.text ?? (opts?.regenerate ? history[history.length - 1]?.content : input) ?? "").trim();
      if (!text || sending) return;

      setError(null);
      setSending(true);
      if (!opts?.regenerate) {
        setInput("");
        setMessages((m) => [...m, { id: uid(), role: "user", content: text, ts: Date.now() }]);
      } else {
        setMessages(history);
      }

      const assistantId = uid();
      setMessages((m) => [...m, { id: assistantId, role: "assistant", content: "", ts: Date.now(), streaming: true }]);

      try {
        const res = await fetch(`${API}/api/public/ai/stream`, {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-Anon-Session": session || "",
          },
          body: JSON.stringify({
            message: text,
            history: history.slice(-10).map((m) => ({ role: m.role, content: m.content })),
            session_id: session || undefined,
          }),
        });

        if (res.status === 429) {
          const e = await res.json().catch(() => ({}));
          throw new Error(e.detail || "Rate limit reached.");
        }
        if (!res.ok || !res.body) throw new Error(`Request failed (${res.status})`);

        const reader = res.body.getReader();
        const decoder = new TextDecoder();
        let acc = "";
        let buffer = "";

        while (true) {
          const { done, value } = await reader.read();
          if (done) break;
          buffer += decoder.decode(value, { stream: true });
          const parts = buffer.split("\n\n");
          buffer = parts.pop() || "";
          for (const part of parts) {
            const line = part.split("\n").find((l) => l.startsWith("data: "));
            if (!line) continue;
            const data = line.slice(6).trim();
            if (data === "[DONE]") continue;
            try {
              const obj = JSON.parse(data);
              if (obj.delta) {
                acc += obj.delta;
                setMessages((m) =>
                  m.map((x) => (x.id === assistantId ? { ...x, content: acc } : x))
                );
              }
              if (obj.error) throw new Error(obj.error);
            } catch {}
          }
        }

        setMessages((m) => m.map((x) => (x.id === assistantId ? { ...x, streaming: false } : x)));

        try {
          const qr = await fetch(`${API}/api/public/ai/quota`, { headers: { "X-Anon-Session": session } });
          if (qr.ok) setQuota(await qr.json());
        } catch {}

        try {
          const sr = await fetch(`${API}/api/public/ai/session`, { method: "POST", headers: { "X-Anon-Session": session } });
          if (sr.ok) {
            const sd = await sr.json();
            if (sd.session_id && sd.session_id !== session) {
              setSession(sd.session_id);
              localStorage.setItem(K_SESS, sd.session_id);
            }
          }
        } catch {}

        setProvider("configured");
      } catch (e: any) {
        setError(e.message || "Something went wrong.");
        setMessages((m) =>
          m.map((x) =>
            x.id === assistantId
              ? { ...x, content: "⚠️ " + (e.message || "Could not get a reply."), streaming: false }
              : x
          )
        );
      } finally {
        setSending(false);
      }
    },
    [messages, input, sending, session]
  );

  function newConversation() {
    setMessages([]);
    setInput("");
    setError(null);
  }

  function copy(text: string) {
    if (typeof navigator !== "undefined" && navigator.clipboard) {
      navigator.clipboard.writeText(text).catch(() => {});
    }
  }

  return (
    <>
      <button
        aria-label={open ? "Close AI assistant" : "Open AI assistant"}
        data-testid="public-ai-trigger"
        onClick={() => setOpen((v) => !v)}
        className="group fixed bottom-20 left-4 z-[60] w-16 h-16 rounded-full shadow-2xl hover:scale-110 active:scale-95 transition-all duration-300 flex items-center justify-center relative overflow-visible"
        style={{
          background: "linear-gradient(135deg, #6366f1 0%, #8b5cf6 50%, #ec4899 100%)",
          boxShadow: "0 0 24px rgba(139, 92, 246, 0.6), 0 8px 32px rgba(99, 102, 241, 0.4)",
        }}
      >
        <span className="absolute inset-0 rounded-full animate-ping opacity-30"
          style={{ background: "linear-gradient(135deg, #6366f1, #ec4899)" }} />
        <span className="absolute inset-0 rounded-full blur-xl opacity-60 group-hover:opacity-100 transition-opacity duration-300"
          style={{ background: "radial-gradient(circle, #a78bfa 0%, transparent 70%)" }} />
        {open ? (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none"
            stroke="white" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round"
            className="w-7 h-7 relative z-10">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        ) : (
          <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="white"
            className="w-8 h-8 relative z-10 drop-shadow-lg">
            <path d="M12 2L13.5 8.5L20 10L13.5 11.5L12 18L10.5 11.5L4 10L10.5 8.5L12 2Z"
              className="group-hover:rotate-45 origin-center transition-transform duration-500"
              style={{ transformOrigin: "12px 10px" }} />
            <path d="M19 3L19.5 5L21.5 5.5L19.5 6L19 8L18.5 6L16.5 5.5L18.5 5L19 3Z"
              opacity="0.9"
              className="group-hover:scale-125 transition-transform duration-300"
              style={{ transformOrigin: "19px 5.5px" }} />
            <path d="M5 15L5.4 16.6L7 17L5.4 17.4L5 19L4.6 17.4L3 17L4.6 16.6L5 15Z"
              opacity="0.85"
              className="group-hover:scale-125 transition-transform duration-300"
              style={{ transformOrigin: "5px 17px" }} />
          </svg>
        )}
        {!open && (
          <span className="absolute -top-1 -right-1 z-20 text-[9px] font-black tracking-wider text-white px-1.5 py-0.5 rounded-full shadow-md"
            style={{ background: "linear-gradient(135deg, #ec4899, #f43f5e)" }}>
            AI
          </span>
        )}
      </button>

      {open && (
        <div
          data-testid="public-ai-panel"
          className="fixed bottom-20 left-4 z-[59] w-[min(420px,calc(100vw-2rem))] h-[min(640px,calc(100vh-8rem))] bg-white rounded-2xl shadow-2xl border border-slate-200 flex flex-col overflow-hidden"
        >
          <div className="bg-gradient-to-r from-blue-600 to-purple-600 text-white px-4 py-3 flex items-center justify-between shrink-0">
            <div>
              <h3 className="font-semibold text-sm">Learn-main AI</h3>
              <p className="text-[10px] opacity-80">Ask anything — no login needed</p>
            </div>
            <div className="flex gap-1">
              <button onClick={newConversation} title="New conversation"
                className="px-2 py-1 rounded hover:bg-white/20 text-xs">＋ New</button>
              <button onClick={() => setOpen(false)} title="Close"
                className="px-2 py-1 rounded hover:bg-white/20 text-xs">×</button>
            </div>
          </div>

          <div ref={scrollRef} className="flex-1 overflow-y-auto p-3 space-y-3 bg-slate-50">
            {messages.length === 0 && (
              <div className="text-center text-sm text-slate-600 py-8 px-2">
                <p className="font-medium text-slate-800 mb-2">Hi! I'm your AI tutor 👋</p>
                <p className="text-xs leading-relaxed mb-3">
                  Ask me about Python, math, computer science, cybersecurity, study planning — anything educational.
                </p>
                <div className="flex flex-col gap-1 text-left max-w-xs mx-auto">
                  {["Explain recursion with an example", "Help me plan revision for 3 exams in 7 days", "What is a SQL JOIN?"].map((s) => (
                    <button key={s} onClick={() => send({ text: s })}
                      className="text-xs text-left px-3 py-2 bg-white border border-slate-200 rounded-lg hover:border-blue-400 hover:bg-blue-50">
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            )}

            {messages.map((m) => (
              <div key={m.id} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
                <div className={`max-w-[88%] rounded-2xl px-3 py-2 text-sm ${
                  m.role === "user" ? "bg-blue-600 text-white" : "bg-white border border-slate-200 text-slate-900"
                }`}>
                  {m.role === "assistant" ? (
                    <div className="prose prose-sm max-w-none prose-pre:my-2 prose-pre:bg-slate-900 prose-pre:text-slate-100 prose-code:before:content-none prose-code:after:content-none break-words">
                      <ReactMarkdown
                        remarkPlugins={[remarkGfm, remarkMath]}
                        rehypePlugins={[rehypeKatex, rehypeHighlight]}
                      >
                        {m.content || (m.streaming ? "…" : "")}
                      </ReactMarkdown>
                    </div>
                  ) : (
                    <div className="whitespace-pre-wrap break-words">{m.content}</div>
                  )}
                  <div className={`mt-1 text-[9px] ${m.role === "user" ? "text-white/70" : "text-slate-400"} flex justify-between gap-2`}>
                    <span>{new Date(m.ts).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}</span>
                    {m.role === "assistant" && !m.streaming && (
                      <button onClick={() => copy(m.content)} className="hover:underline">copy</button>
                    )}
                  </div>
                </div>
              </div>
            ))}

            {error && (
              <div className="bg-red-50 border border-red-200 rounded-lg px-3 py-2 text-xs text-red-700">
                {error}
              </div>
            )}
          </div>

          {messages.length > 0 && (
            <div className="bg-slate-100 border-t px-3 py-1 text-[10px] text-slate-500 flex justify-between shrink-0">
              <span>{quota ? `${quota.hour_used}/${quota.hour_limit} this hour` : "ready"}</span>
              <div className="flex gap-2">
                <button onClick={() => setMessages([])} className="hover:underline">Clear</button>
                {messages[messages.length - 1]?.role === "assistant" && !sending && (
                  <button onClick={() => send({ regenerate: true })} className="hover:underline">Regenerate</button>
                )}
              </div>
            </div>
          )}

          <form onSubmit={(e) => { e.preventDefault(); send(); }} className="border-t bg-white p-2 flex gap-2 shrink-0">
            <input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask anything…"
              disabled={sending}
              maxLength={4000}
              className="flex-1 border border-slate-300 rounded-full px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:bg-slate-100"
            />
            <button type="submit" disabled={sending || !input.trim()}
              className="bg-blue-600 text-white rounded-full px-4 py-2 text-sm disabled:opacity-50">
              {sending ? "…" : "Send"}
            </button>
          </form>
        </div>
      )}
    </>
  );
}
