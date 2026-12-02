import Link from "next/link";
import { useEffect, useState } from "react";

interface Me {
  id?: number | string;
  role?: string;
  full_name?: string;
  email?: string;
}

const API = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export function HeaderActions() {
  const [user, setUser] = useState<Me | null>(null);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    let cancel = false;
    fetch(`${API}/api/auth/me`, { credentials: "include" })
      .then((r) => (r.ok ? r.json() : null))
      .catch(() => null)
      .then((d) => { if (!cancel) { setUser(d); setReady(true); } });
    return () => { cancel = true; };
  }, []);

  if (!ready || !user) return null;

  const isAdmin = user.role === "admin";
  const isStudent = user.role === "student";
  const isStaff = user.role === "staff";

  return (
    <div
      data-testid="header-actions"
      className="fixed top-3 right-3 z-50 flex items-center gap-1 bg-white/95 backdrop-blur border border-slate-200 rounded-full shadow-lg px-1.5 py-1.5"
    >
      <Link
        href="/student/study-assistant"
        title="AI Tutor"
        className="flex items-center gap-1 px-2.5 py-1 rounded-full hover:bg-blue-50 text-slate-700 text-xs sm:text-sm"
      >
        <span className="text-base">🤖</span>
        <span className="hidden sm:inline">AI</span>
      </Link>

      <Link
        href="/messages"
        title="Messages (students & staff only)"
        className="flex items-center gap-1 px-2.5 py-1 rounded-full hover:bg-blue-50 text-slate-700 text-xs sm:text-sm"
      >
        <span className="text-base">💬</span>
        <span className="hidden sm:inline">Messages</span>
      </Link>

      {isAdmin && (
        <Link
          href="/admin/credentials"
          title="Admin credentials"
          className="flex items-center gap-1 px-2.5 py-1 rounded-full bg-red-50 hover:bg-red-100 text-red-700 text-xs sm:text-sm border border-red-200"
        >
          <span className="text-base">🔐</span>
          <span className="hidden sm:inline">Admin</span>
        </Link>
      )}

      <span
        className="ml-1 px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 text-[10px] uppercase tracking-wide"
        title={`${user.email || ""} (${user.role})`}
      >
        {user.role || "user"}
      </span>
    </div>
  );
}
