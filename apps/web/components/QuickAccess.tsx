import Link from "next/link";

const LINKS = [
  { href: "/student/study-assistant", label: "AI Tutor",      icon: "🤖" },
  { href: "/student/notifications",   label: "Notifications", icon: "🔔" },
  { href: "/groups",                  label: "Groups",        icon: "👥" },
  { href: "/meetings/test-room",      label: "Meetings",      icon: "📹" },
];

export function QuickAccess() {
  return (
    <>
      <div className="h-16" aria-hidden="true" />
      <footer
        role="contentinfo"
        data-testid="quick-access-footer"
        className="fixed bottom-0 left-0 right-0 z-40 bg-white/95 backdrop-blur border-t border-slate-200 shadow-[0_-4px_12px_rgba(0,0,0,0.05)]"
      >
        <nav className="max-w-6xl mx-auto px-3 py-2 flex items-center justify-center gap-1 sm:gap-2 overflow-x-auto">
          {LINKS.map((l) => (
            <Link
              key={l.href}
              href={l.href}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg hover:bg-slate-100 text-slate-700 text-xs sm:text-sm font-medium whitespace-nowrap"
            >
              <span className="text-base">{l.icon}</span>
              <span>{l.label}</span>
            </Link>
          ))}
        </nav>
      </footer>
    </>
  );
}
