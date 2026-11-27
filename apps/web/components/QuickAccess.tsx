import { useState } from "react";
import Link from "next/link";

const LINKS = [
  { href: "/student/study-assistant", label: "AI Tutor",      icon: "🤖" },
  { href: "/student/notifications",   label: "Notifications", icon: "🔔" },
  { href: "/groups",                  label: "Groups",        icon: "👥" },
  { href: "/meetings",                label: "Meetings",      icon: "📹" },
];

export function QuickAccess() {
  const [open, setOpen] = useState(false);
  return (
    <div className="fixed bottom-4 right-4 z-50">
      {open && (
        <div className="mb-2 bg-white border shadow-lg rounded-lg p-2 space-y-1 min-w-[180px]">
          {LINKS.map((l) => (
            <Link key={l.href} href={l.href} className="flex items-center gap-2 px-3 py-2 rounded hover:bg-slate-100 text-sm text-slate-800">
              <span>{l.icon}</span><span>{l.label}</span>
            </Link>
          ))}
        </div>
      )}
      <button onClick={() => setOpen((v) => !v)} title="Quick access" className="w-12 h-12 rounded-full bg-blue-600 text-white shadow-lg hover:bg-blue-700 flex items-center justify-center text-xl">
        {open ? "×" : "☰"}
      </button>
    </div>
  );
}
