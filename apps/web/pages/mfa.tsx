import { useState } from "react";
import { useRouter } from "next/router";
import Link from "next/link";

export default function MFALogin() {
  const router = useRouter();
  const [code, setCode] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const [mode, setMode] = useState<"totp" | "recovery">("totp");

  async function verify(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    setLoading(true);

    const pendingSessionId = typeof router.query.session === "string" ? router.query.session : "";
    const endpoint = mode === "totp" ? "/api/auth-mfa/login" : "/api/auth-mfa/recover-login";
    const payload = mode === "totp"
      ? { pendingSessionId, code: code.trim() }
      : { pendingSessionId, recoveryCode: code.trim().toUpperCase() };
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    setLoading(false);

    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not verify your MFA code.");
      return;
    }

    const body = await response.json();
    const role = body.role;
    if (role === "admin") router.push("/admin/dashboard");
    else if (role === "staff") router.push("/staff/dashboard");
    else if (role === "guardian") router.push("/guardian/dashboard");
    else router.push("/student/dashboard");
  }

  return (
    <main className="min-h-screen grid place-items-center bg-bg px-4">
      <section className="w-full max-w-md rounded-xl border border-border bg-surface p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-fg">Two-factor verification</h1>
        <p className="mt-2 text-sm text-fg-muted">Enter the code from your authenticator app or use a saved recovery code.</p>
        <div className="mt-5 flex rounded-lg border border-border p-1" aria-label="MFA verification method">
          <button type="button" onClick={() => { setMode("totp"); setCode(""); }} className={`flex-1 rounded px-3 py-2 text-sm ${mode === "totp" ? "bg-brand-50 text-brand-700" : "text-fg-muted"}`}>Authenticator</button>
          <button type="button" onClick={() => { setMode("recovery"); setCode(""); }} className={`flex-1 rounded px-3 py-2 text-sm ${mode === "recovery" ? "bg-brand-50 text-brand-700" : "text-fg-muted"}`}>Recovery code</button>
        </div>
        <form onSubmit={verify} className="mt-5 space-y-4">
          {error && <div role="alert" className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
          <label htmlFor="mfa-code" className="block text-sm font-medium text-fg">Authentication code</label>
          <input
            id="mfa-code"
            inputMode={mode === "totp" ? "numeric" : "text"}
            autoComplete={mode === "totp" ? "one-time-code" : "off"}
            pattern={mode === "totp" ? "[0-9]*" : undefined}
            maxLength={mode === "totp" ? 6 : 20}
            required
            value={code}
            onChange={(event) => setCode(mode === "totp" ? event.target.value.replace(/[^0-9]/g, "") : event.target.value.replace(/[^A-Za-z0-9]/g, "").toUpperCase())}
            className="block w-full rounded-lg border border-border px-3 py-3 text-center text-xl tracking-[0.35em]"
          />
          <button type="submit" disabled={loading || (mode === "totp" ? code.length !== 6 : code.length < 8)} className="w-full rounded-lg bg-brand-600 px-4 py-3 text-sm font-semibold text-white disabled:opacity-50">
            {loading ? "Verifying…" : "Verify and sign in"}
          </button>
        </form>
        <Link href="/login" className="mt-5 inline-block text-sm font-medium text-brand-600">Back to login</Link>
      </section>
    </main>
  );
}
