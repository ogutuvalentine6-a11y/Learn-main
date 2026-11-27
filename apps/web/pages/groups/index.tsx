import { useEffect, useState } from "react";
import Head from "next/head";
import { apiFetch, API_BASE_URL } from "@/lib/api";

type Group = {
  id: number;
  name: string;
  description?: string | null;
  subject?: string | null;
  owner_id?: number;
  member_count?: number;
};

export default function GroupsPage() {
  const [groups, setGroups] = useState<Group[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [creating, setCreating] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [subject, setSubject] = useState("");

  async function load() {
    setLoading(true);
    setError(null);
    try {
      const raw = await apiFetch<any>("/api/groups");
      const list = Array.isArray(raw) ? raw : (raw?.items ?? raw?.data ?? []);
      setGroups(list);
    } catch (e: any) {
      setError(e?.message || String(e));
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => { load(); }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    setCreating(true);
    setError(null);
    try {
      const created = await apiFetch<Group>("/api/groups", {
        method: "POST",
        body: JSON.stringify({
          name: name.trim(),
          description: description.trim() || undefined,
          subject: subject.trim() || undefined,
        }),
      });
      setGroups((g) => [created, ...g]);
      setName(""); setDescription(""); setSubject("");
    } catch (err: any) {
      setError(err?.message || String(err));
    } finally {
      setCreating(false);
    }
  }

  async function handleJoin(id: number) {
    setError(null);
    try {
      await apiFetch(`/api/groups/${id}/join`, { method: "POST" });
      setGroups((g) =>
        g.map((x) => (x.id === id ? { ...x, member_count: (x.member_count || 0) + 1 } : x))
      );
    } catch (err: any) {
      setError(err?.message || String(err));
    }
  }

  return (
    <>
      <Head><title>Groups · Learn</title></Head>
      <div className="min-h-screen bg-slate-50">
        <div className="max-w-4xl mx-auto px-4 py-8">
          <div className="flex items-center justify-between mb-6">
            <div>
              <h1 className="text-2xl font-semibold">Groups</h1>
              <p className="text-sm text-slate-500">Browse, join, or create study groups</p>
            </div>
            <button onClick={load} disabled={loading}
              className="text-sm px-3 py-1.5 border rounded hover:bg-slate-100 disabled:opacity-50">
              {loading ? "Loading…" : "Refresh"}
            </button>
          </div>
          {error && (
            <div className="mb-4 p-3 bg-red-50 border border-red-200 text-red-700 text-sm rounded">
              {error}
            </div>
          )}
          <form onSubmit={handleCreate} className="bg-white border rounded-lg p-4 mb-6 space-y-2">
            <h2 className="font-semibold text-sm text-slate-700 mb-2">Create a group</h2>
            <input value={name} onChange={(e) => setName(e.target.value)}
              placeholder="Group name (required)" required
              className="w-full border rounded px-3 py-2 text-sm" />
            <input value={subject} onChange={(e) => setSubject(e.target.value)}
              placeholder="Subject (optional)"
              className="w-full border rounded px-3 py-2 text-sm" />
            <textarea value={description} onChange={(e) => setDescription(e.target.value)}
              placeholder="Description (optional)" rows={2}
              className="w-full border rounded px-3 py-2 text-sm" />
            <button type="submit" disabled={creating || !name.trim()}
              className="bg-blue-600 text-white text-sm rounded px-4 py-2 disabled:opacity-50">
              {creating ? "Creating…" : "Create group"}
            </button>
          </form>
          {!loading && groups.length === 0 && !error && (
            <p className="text-slate-500 text-sm">No groups yet — be the first to create one.</p>
          )}
          <ul className="space-y-3">
            {groups.map((g) => (
              <li key={g.id} className="bg-white border rounded-lg p-4 flex items-start justify-between gap-3">
                <div className="flex-1">
                  <h3 className="font-semibold">{g.name}</h3>
                  {g.subject && <p className="text-xs text-slate-500">{g.subject}</p>}
                  {g.description && <p className="text-sm text-slate-600 mt-1">{g.description}</p>}
                </div>
                <button onClick={() => handleJoin(g.id)}
                  className="text-sm px-3 py-1.5 bg-blue-600 text-white rounded hover:bg-blue-700">
                  Join
                </button>
              </li>
            ))}
          </ul>
          <p className="text-xs text-slate-400 mt-6">
            Backend: <code className="bg-slate-100 px-1 rounded">{API_BASE_URL}</code>
          </p>
        </div>
      </div>
    </>
  );
}
