import { useState } from "react";
import Link from "next/link";

export default function ForgotPassword() {
  const [email, setEmail] = useState("");
  const [sent, setSent] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    const response = await fetch("/api/auth-password/reset-request", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email }),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not request a password reset.");
      return;
    }
    setSent(true);
  }

  return (
    <main className="min-h-screen grid place-items-center bg-bg px-4">
      <section className="w-full max-w-md rounded-xl border border-border bg-surface p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-fg">Reset password</h1>
        {sent ? (
          <div role="status" className="mt-4 text-sm text-fg-muted">If the account exists, reset instructions have been requested.</div>
        ) : (
          <form onSubmit={submit} className="mt-5 space-y-4">
            {error && <div role="alert" className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
            <label htmlFor="reset-email" className="block text-sm font-medium text-fg">Email address</label>
            <input id="reset-email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="block w-full rounded-lg border border-border px-3 py-3 text-sm" />
            <button type="submit" className="w-full rounded-lg bg-brand-600 px-4 py-3 text-sm font-semibold text-white">Request reset</button>
          </form>
        )}
        <Link href="/login" className="mt-5 inline-block text-sm font-medium text-brand-600">Back to login</Link>
      </section>
    </main>
  );
}
