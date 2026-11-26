import { useEffect, useState } from "react";
import { useRouter } from "next/router";
import Layout from "@/components/Layout";

interface Institution {
  id: string;
  name: string;
  kind: string;
  parentId?: string | null;
  status: "active" | "archived";
}

export default function AdminInstitutions() {
  const router = useRouter();
  const [me, setMe] = useState<any>(null);
  const [institutions, setInstitutions] = useState<Institution[]>([]);
  const [name, setName] = useState("");
  const [kind, setKind] = useState("institution");
  const [parentId, setParentId] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch("/api/auth-me").then((r) => r.ok ? r.json() : null).then((u) => {
      if (!u) router.push("/login");
      else if (u.role !== "admin") router.push(`/${u.role}/dashboard`);
      else setMe(u);
    });
  }, [router]);

  async function load() {
    setLoading(true);
    const response = await fetch("/api/institutions");
    if (!response.ok) {
      setError("Could not load institutions.");
    } else {
      setInstitutions(await response.json());
    }
    setLoading(false);
  }

  useEffect(() => { if (me) load(); }, [me]);

  async function createInstitution() {
    setError("");
    if (!name.trim()) {
      setError("Institution name is required.");
      return;
    }
    const response = await fetch("/api/institutions", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name: name.trim(), kind, parentId: parentId || null }),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.error || body.detail || "Could not create institution.");
      return;
    }
    setName("");
    setParentId("");
    await load();
  }

  if (!me) return null;

  return (
    <Layout role="admin" name={me.fullName}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Institutions</h1>
        <p className="mt-1 text-sm text-gray-500">Create and manage the institutional hierarchy.</p>
      </div>

      {error && <div role="alert" className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}

      <section className="mb-6 rounded-xl border border-gray-200 bg-white p-5" aria-labelledby="create-institution">
        <h2 id="create-institution" className="mb-4 font-semibold">Create institution</h2>
        <div className="grid gap-3 md:grid-cols-3">
          <input value={name} onChange={(e) => setName(e.target.value)} placeholder="Institution name" className="rounded border px-3 py-2 text-sm" />
          <select value={kind} onChange={(e) => setKind(e.target.value)} className="rounded border px-3 py-2 text-sm">
            <option value="network">Education network</option>
            <option value="authority">Education authority</option>
            <option value="group">Institution group</option>
            <option value="institution">Institution</option>
            <option value="campus">Campus</option>
            <option value="faculty">Faculty</option>
            <option value="department">Department</option>
            <option value="programme">Programme</option>
            <option value="class">Class</option>
            <option value="learning_group">Learning group</option>
          </select>
          <select value={parentId} onChange={(e) => setParentId(e.target.value)} className="rounded border px-3 py-2 text-sm">
            <option value="">No parent</option>
            {institutions.map((institution) => <option key={institution.id} value={institution.id}>{institution.name}</option>)}
          </select>
        </div>
        <button type="button" onClick={createInstitution} className="mt-4 rounded bg-brand-600 px-4 py-2 text-sm text-white">Create institution</button>
      </section>

      <section className="rounded-xl border border-gray-200 bg-white p-5" aria-labelledby="institution-list">
        <h2 id="institution-list" className="mb-4 font-semibold">Institution directory</h2>
        {loading ? <p className="text-sm text-gray-500">Loading…</p> : institutions.length === 0 ? (
          <p className="text-sm text-gray-500">No institutions have been created.</p>
        ) : (
          <ul className="divide-y">
            {institutions.map((institution) => (
              <li key={institution.id} className="flex items-center justify-between py-3">
                <div><p className="font-medium">{institution.name}</p><p className="text-xs text-gray-500">{institution.kind.replace(/_/g, " ")}</p></div>
                <span className="rounded-full bg-green-50 px-2 py-1 text-xs text-green-700">{institution.status}</span>
              </li>
            ))}
          </ul>
        )}
      </section>
    </Layout>
  );
}
