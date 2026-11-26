/**
 * AI Study Assistant — new page, additive.
 * Calls POST /api/study-assistant/chat (Patch 1).
 * No imports from existing app components — self-contained.
 */
import { useEffect, useRef, useState } from "react";
import Head from "next/head";
import { apiFetch, API_BASE_URL } from "@/lib/api";

type ChatMsg = { role: "user" | "assistant"; content: string };

export default function StudyAssistantPage() {
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      role: "assistant",
      content:
        "Hi! I'm your study tutor. Ask me anything about your courses, or paste some text you want explained.",
    },
  ]);
  const [input, setInput] = useState("");
  const [sending, setSending] = useState(false);
  const [provider, setProvider] = useState<string>("");
  const [error, setError] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    apiFetch<{ status: string; provider: string }>("/api/study-assistant/health")
      .then((d) => setProvider(d.provider))
      .catch(() => setProvider("unreachable"));
  }, []);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, sending]);

  async function handleSend(e?: React.FormEvent) {
    e?.preventDefault();
    const text = input.trim();
    if (!text || sending) return;

    setError(null);
    setInput("");
    setSending(true);

    const history = messages.map((m) => ({ role: m.role, content: m.content }));
    setMessages((m) => [...m, { role: "user", content: text }]);

    try {
      const res = await apiFetch<{ reply: string }>("/api/study-assistant/chat", {
        method: "POST",
        body: JSON.stringify({ message: text, history, context: "" }),
      });
      setMessages((m) => [...m, { role: "assistant", content: res.reply }]);
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : String(err);
      setError(msg);
      setMessages((m) => [
        ...m,
        {
          role: "assistant",
          content:
            "I couldn't reach the tutor service. Check that the backend is running on " +
            API_BASE_URL,
        },
      ]);
    } finally {
      setSending(false);
    }
  }

  const providerBadge =
    provider === "OpenAIProvider"
      ? "bg-green-100 text-green-800"
      : provider === "MockProvider"
      ? "bg-amber-100 text-amber-800"
      : "bg-slate-100 text-slate-700";

  return (
    <>
      <Head>
        <title>AI Study Assistant · Learn</title>
      </Head>
      <div className="min-h-screen bg-slate-50">
        <div className="max-w-3xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-2xl font-semibold text-slate-900">AI Study Assistant</h1>
              <p className="text-sm text-slate-500">
                Ask a question, get an explanation, or paste course text.
              </p>
            </div>
            <span
              className={`text-xs px-2 py-1 rounded ${providerBadge}`}
              title={`Backend: ${API_BASE_URL}`}
            >
              provider: {provider || "…"}
            </span>
          </div>

          <div className="bg-white border border-slate-200 rounded-xl shadow-sm overflow-hidden flex flex-col h-[70vh]">
            <div ref={scrollRef} className="flex-1 overflow-y-auto p-4 space-y-3">
              {messages.map((m, i) => (
                <div
                  key={i}
                  className={`flex ${
                    m.role === "user" ? "justify-end" : "justify-start"
                  }`}
                >
                  <div
                    className={`max-w-[80%] rounded-2xl px-4 py-2 text-sm whitespace-pre-wrap ${
                      m.role === "user"
                        ? "bg-blue-600 text-white"
                        : "bg-slate-100 text-slate-900"
                    }`}
                  >
                    {m.content}
                  </div>
                </div>
              ))}
              {sending && (
                <div className="flex justify-start">
                  <div className="bg-slate-100 text-slate-500 rounded-2xl px-4 py-2 text-sm italic">
                    thinking…
                  </div>
                </div>
              )}
            </div>

            {error && (
              <div className="px-4 py-2 text-xs text-red-700 bg-red-50 border-t border-red-200">
                {error}
              </div>
            )}

            <form
              onSubmit={handleSend}
              className="border-t border-slate-200 p-3 flex gap-2"
            >
              <input
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Ask the tutor…"
                disabled={sending}
                className="flex-1 border border-slate-300 rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
              <button
                type="submit"
                disabled={sending || !input.trim()}
                className="bg-blue-600 text-white text-sm rounded-lg px-4 py-2 disabled:opacity-50"
              >
                Send
              </button>
            </form>
          </div>

          <p className="text-xs text-slate-400 mt-3">
            Backend: <code className="bg-slate-100 px-1 rounded">{API_BASE_URL}</code>{" "}
            · Endpoint: <code className="bg-slate-100 px-1 rounded">POST /api/study-assistant/chat</code>
          </p>
        </div>
      </div>
    </>
  );
}
