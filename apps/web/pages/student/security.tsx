import { useEffect, useState } from "react";
import { useRouter } from "next/router";
import Layout from "@/components/Layout";

export default function StudentSecurity() {
  const router = useRouter();
  const [me, setMe] = useState<any>(null);
  const [secret, setSecret] = useState("");
  const [uri, setUri] = useState("");
  const [codes, setCodes] = useState<string[]>([]);
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    fetch("/api/auth-me").then((r) => r.ok ? r.json() : null).then((u) => {
      if (!u) router.push("/login");
      else setMe(u);
    });
  }, [router]);

  async function enroll() {
    setError("");
    setMessage("");
    const response = await fetch("/api/auth-mfa/enroll", { method: "POST" });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not start MFA enrollment.");
      return;
    }
    const body = await response.json();
    setSecret(body.secret);
    setUri(body.otpauthUri);
    setCodes(body.recoveryCodes || []);
  }

  async function verify() {
    setError("");
    setMessage("");
    const response = await fetch("/api/auth-mfa/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ code }),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not verify the MFA code.");
      return;
    }
    setMessage("Multi-factor authentication is enabled.");
  }

  async function revokeSessions() {
    setError("");
    const response = await fetch("/api/auth-sessions/revoke-all", { method: "POST" });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not revoke sessions.");
      return;
    }
    setMessage("All sessions were revoked.");
  }

  if (!me) return null;

  return (
    <Layout role={me.role} name={me.fullName}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Security</h1>
        <p className="mt-1 text-sm text-gray-500">Manage MFA and active sessions.</p>
      </div>

      {error && <div role="alert" className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {message && <div role="status" className="mb-4 rounded border border-green-200 bg-green-50 p-3 text-sm text-green-700">{message}</div>}

      <section className="mb-6 rounded-xl border border-gray-200 bg-white p-5" aria-labelledby="mfa-heading">
        <h2 id="mfa-heading" className="font-semibold">Authenticator app</h2>
        <p className="mt-1 text-sm text-gray-500">Enroll a TOTP authenticator or recover a new setup.</p>
        <button type="button" onClick={enroll} className="mt-4 rounded bg-brand-600 px-4 py-2 text-sm text-white">Start enrollment</button>

        {secret && (
          <div className="mt-5 space-y-4">
            <div>
              <p className="text-sm font-medium">Manual setup key</p>
              <code className="mt-1 block break-all rounded bg-gray-50 p-3 text-sm">{secret}</code>
            </div>
            {uri && <p className="text-xs text-gray-500">Authenticator URI: {uri}</p>}
            {codes.length > 0 && (
              <div>
                <p className="text-sm font-medium">Recovery codes — save these once</p>
                <ul className="mt-2 grid gap-2 sm:grid-cols-2">
                  {codes.map((item) => <li key={item}><code className="block rounded bg-gray-50 p-2 text-sm">{item}</code></li>)}
                </ul>
              </div>
            )}
            <div className="flex flex-col gap-2 sm:flex-row">
              <input inputMode="numeric" maxLength={6} value={code} onChange={(event) => setCode(event.target.value.replace(/[^0-9]/g, ""))} placeholder="6-digit code" className="rounded border px-3 py-2 text-sm" />
              <button type="button" onClick={verify} disabled={code.length !== 6} className="rounded bg-brand-600 px-4 py-2 text-sm text-white disabled:opacity-50">Verify enrollment</button>
            </div>
          </div>
        )}
      </section>

      <section className="rounded-xl border border-red-200 bg-white p-5" aria-labelledby="sessions-heading">
        <h2 id="sessions-heading" className="font-semibold">Active sessions</h2>
        <p className="mt-1 text-sm text-gray-500">Revoke this and any other active login sessions.</p>
        <button type="button" onClick={revokeSessions} className="mt-4 rounded border border-red-300 px-4 py-2 text-sm font-medium text-red-700">Revoke all sessions</button>
      </section>
    </Layout>
  );
}
