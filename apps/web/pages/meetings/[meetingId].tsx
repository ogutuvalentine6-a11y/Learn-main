import { useEffect, useRef, useState } from "react";
import { useRouter } from "next/router";
import Head from "next/head";
import { API_BASE_URL } from "@/lib/api";
import { openMeetingSocket, MeetingSocket } from "@/lib/ws";

type Msg = { sender: number; body: string; ts: number };

export default function MeetingRoomPage() {
  const router = useRouter();
  const { meetingId } = router.query as { meetingId?: string };
  const [connected, setConnected] = useState(false);
  const [members, setMembers] = useState<number[]>([]);
  const [messages, setMessages] = useState<Msg[]>([]);
  const [input, setInput] = useState("");
  const [selfId, setSelfId] = useState<number>(0);
  const socketRef = useRef<MeetingSocket | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!meetingId) return;
    const existing = typeof window !== "undefined" ? localStorage.getItem("learn_demo_user_id") : null;
    const uid = existing ? parseInt(existing, 10) : Math.floor(Math.random() * 100000) + 100;
    if (typeof window !== "undefined" && !existing) localStorage.setItem("learn_demo_user_id", String(uid));
    setSelfId(uid);
    const sock = openMeetingSocket(meetingId, uid, "demo", (msg) => {
      if (msg.event === "presence") setMembers(msg.members || []);
      else if (msg.event === "chat") setMessages((m) => [...m, { sender: msg.sender, body: msg.body, ts: Date.now() }]);
    });
    socketRef.current = sock;
    const t = setInterval(() => {
      if (sock.isOpen()) {
        setConnected(true);
        sock.send({ event: "presence" });
        clearInterval(t);
      }
    }, 100);
    return () => { clearInterval(t); sock.close(); };
  }, [meetingId]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages]);

  function sendChat(e: React.FormEvent) {
    e.preventDefault();
    const text = input.trim();
    if (!text || !socketRef.current) return;
    socketRef.current.send({ event: "chat", body: text });
    setMessages((m) => [...m, { sender: selfId, body: text, ts: Date.now() }]);
    setInput("");
  }

  if (!meetingId) return null;

  return (
    <>
      <Head><title>Meeting {meetingId} · Learn</title></Head>
      <div className="min-h-screen bg-slate-900 text-white">
        <div className="max-w-6xl mx-auto px-4 py-6">
          <header className="flex items-center justify-between mb-4">
            <div>
              <h1 className="text-xl font-semibold">Meeting {meetingId}</h1>
              <p className="text-xs text-slate-400">You are #{selfId} · {members.length} participant{members.length === 1 ? "" : "s"}</p>
            </div>
            <span className={`text-xs px-2 py-1 rounded ${connected ? "bg-green-500/20 text-green-300" : "bg-red-500/20 text-red-300"}`}>
              {connected ? "● connected" : "● disconnected"}
            </span>
          </header>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="md:col-span-2 bg-black rounded-xl aspect-video flex items-center justify-center">
              <div className="text-center text-slate-400">
                <p className="text-lg">Video</p>
                <p className="text-xs mt-1">WebRTC stream lands in a future patch.<br />Signaling + chat are live.</p>
              </div>
            </div>
            <aside className="bg-slate-800 rounded-xl flex flex-col h-[60vh] md:h-auto">
              <div className="px-4 py-3 border-b border-slate-700 text-sm font-medium">Participants ({members.length})</div>
              <div className="px-4 py-2 text-xs text-slate-400 flex flex-wrap gap-1">
                {members.map((id) => (
                  <span key={id} className={`px-2 py-0.5 rounded ${id === selfId ? "bg-blue-600 text-white" : "bg-slate-700"}`}>#{id}</span>
                ))}
              </div>
              <div ref={scrollRef} className="flex-1 overflow-y-auto px-3 py-2 space-y-2">
                {messages.length === 0 && <p className="text-xs text-slate-500 italic">No messages yet — say hello.</p>}
                {messages.map((m, i) => (
                  <div key={i} className={`flex ${m.sender === selfId ? "justify-end" : "justify-start"}`}>
                    <div className={`max-w-[85%] rounded-lg px-3 py-1.5 text-sm ${m.sender === selfId ? "bg-blue-600 text-white" : "bg-slate-700 text-slate-100"}`}>
                      <div className="text-[10px] opacity-70">#{m.sender}</div>{m.body}
                    </div>
                  </div>
                ))}
              </div>
              <form onSubmit={sendChat} className="border-t border-slate-700 p-2 flex gap-2">
                <input value={input} onChange={(e) => setInput(e.target.value)} placeholder="Message…"
                  className="flex-1 bg-slate-900 border border-slate-700 rounded px-2 py-1.5 text-sm focus:outline-none focus:border-blue-500" />
                <button type="submit" disabled={!connected} className="bg-blue-600 text-white rounded px-3 py-1.5 text-sm disabled:opacity-50">Send</button>
              </form>
            </aside>
          </div>
          <p className="text-xs text-slate-500 mt-3">
            Backend: <code className="bg-slate-800 px-1 rounded">{API_BASE_URL}</code> · WS: <code className="bg-slate-800 px-1 rounded">/ws/meeting/{meetingId}</code>
          </p>
        </div>
      </div>
    </>
  );
}
