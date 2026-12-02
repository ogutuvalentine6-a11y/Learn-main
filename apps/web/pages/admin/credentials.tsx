import { useEffect, useState } from "react";
import Head from "next/head";

const API = process.env.NEXT_PUBLIC_API_BASE_URL || "";

interface Safe { [k: string]: string }
interface Sensitive { [k: string]: { masked: string; present: boolean } }
interface AuditEntry {
  ts?: string;
  user_id?: number;
  action?: string;
  ip?: string;
}

export default function AdminCredentialsPage() {
  const [safe, setSafe] = useState<Safe>({});
  const [sensitive, setSensitive] = useState<Sensitive>({});
  const [audit, setAudit] = useState<AuditEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const r = await fetch(`${API}/api/admin/credentials`, { credentials: "include" });
      if (r.status === 403 || r.status === 401) {
        throw new Error("Access denied. Admin role required.");
      }
      if (!r.ok) throw new Error(await r.text());
      const d = await r.json();
      setSafe(d.safe || {});
      setSensitive(d.sensitive || {});
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  async function loadAudit() {
    try {
      const r = await fetch(`${API}/api/admin/audit-log?limit=50`, { credentials: "include" });
      if (!r.ok) return;
      const d = await r.json();
      setAudit(d.entries || []);
    } catch {}
  }

  useEffect(() => { load(); loadAudit(); }, []);

  return (
    <>
      <Head><title>Admin · Credentials</title></Head>
      <div className="min-h-screen bg-slate-50 pb-20">
        <div className="max-w-4xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-2xl font-semibold flex items-center gap-2">
                🔐 Admin Credentials
              </h1>
              <p className="text-sm text-slate-500">
                Enterprise view — masked by default, all access audited
              </p>
            </div>
            <button onClick={() => { load(); loadAudit(); }} disabled={loading}
              className="text-sm px-3 py-1.5 border rounded hover:bg-slate-100 disabled:opacity-50">
              {loading ? "Loading…" : "Refresh"}
            </button>
          </div>

          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded">
              {error}
            </div>
          )}

          <section className="mb-6">
            <h2 className="text-sm font-semibold uppercase text-slate-500 mb-2">Configuration (public)</h2>
            <div className="bg-white border rounded-lg divide-y">
              {Object.entries(safe).map(([k, v]) => (
                <div key={k} className="flex items-center justify-between px-4 py-2">
                  <span className="text-sm text-slate-600 font-mono">{k}</span>
                  <span className="text-sm text-slate-900">{v || <em className="text-slate-400">—</em>}</span>
                </div>
              ))}
            </div>
          </section>

          <section className="mb-6">
            <div className="flex items-center justify-between mb-2">
              <h2 className="text-sm font-semibold uppercase text-slate-500">Secrets (masked; values cannot be revealed)</h2>
            </div>
            <div className="bg-white border rounded-lg divide-y">
              {Object.entries(sensitive).map(([k, info]) => (
                <div key={k} className="flex items-center justify-between px-4 py-2">
                  <span className="text-sm text-slate-600 font-mono">{k}</span>
                  <span className={`text-sm font-mono ${info.present ? "text-slate-900" : "text-slate-400"}`}>
                    {info.masked || <em>not set</em>}
                  </span>
                </div>
              ))}
            </div>
          </section>

          <section>
            <h2 className="text-sm font-semibold uppercase text-slate-500 mb-2">Recent audit log</h2>
            <div className="bg-white border rounded-lg overflow-hidden">
              {audit.length === 0 && (
                <p className="text-sm text-slate-500 p-4">No audit entries yet.</p>
              )}
              {audit.map((e, i) => (
                <div key={i} className="px-4 py-2 border-b last:border-b-0 text-xs font-mono text-slate-600">
                  <span className="text-slate-400">{e.ts}</span>
                  {" · "}
                  <span className="text-blue-700">{e.action}</span>
                  {" · user "}
                  <span>{e.user_id}</span>
                  {e.ip && <> · from {e.ip}</>}
                </div>
              ))}
            </div>
          </section>
        </div>
      </div>
    </>
  );
}
