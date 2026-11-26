import { useState } from "react";
import { useRouter } from "next/router";
import Link from "next/link";

export default function ResetPassword() {
  const router = useRouter();
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [complete, setComplete] = useState(false);

  async function submit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    const token = typeof router.query.token === "string" ? router.query.token : "";
    if (!token) {
      setError("This reset link is missing its token.");
      return;
    }
    const response = await fetch("/api/auth-password/reset", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ token, newPassword: password }),
    });
    if (!response.ok) {
      const body = await response.json();
      setError(body.detail || "Could not reset password.");
      return;
    }
    setComplete(true);
  }

  return (
    <main className="min-h-screen grid place-items-center bg-bg px-4">
      <section className="w-full max-w-md rounded-xl border border-border bg-surface p-6 shadow-sm">
        <h1 className="text-2xl font-bold text-fg">Choose a new password</h1>
        {complete ? (
          <div className="mt-4"><p role="status" className="text-sm text-fg-muted">Password updated. Existing sessions were revoked.</p><Link href="/login" className="mt-4 inline-block rounded bg-brand-600 px-4 py-2 text-sm text-white">Sign in</Link></div>
        ) : (
          <form onSubmit={submit} className="mt-5 space-y-4">
            {error && <div role="alert" className="rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
            <label htmlFor="new-password" className="block text-sm font-medium text-fg">New password</label>
            <input id="new-password" type="password" required minLength={8} value={password} onChange={(e) => setPassword(e.target.value)} className="block w-full rounded-lg border border-border px-3 py-3 text-sm" />
            <p className="text-xs text-fg-muted">Use uppercase, lowercase, number and special character.</p>
            <button type="submit" className="w-full rounded-lg bg-brand-600 px-4 py-3 text-sm font-semibold text-white">Update password</button>
          </form>
        )}
      </section>
    </main>
  );
}
