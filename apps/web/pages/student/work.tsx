import { useEffect, useState } from "react";
import { useRouter } from "next/router";
import Layout from "@/components/Layout";

interface WorkNote {
  id: string;
  title: string;
  content: string;
  visibility: string;
  updatedAt: string;
}

interface WorkTask {
  id: string;
  title: string;
  description: string;
  status: "pending" | "in_progress" | "completed" | "cancelled";
  priority: "low" | "medium" | "high" | "critical";
  dueAt?: string | null;
}

export default function StudentWork() {
  const router = useRouter();
  const [me, setMe] = useState<any>(null);
  const [notes, setNotes] = useState<WorkNote[]>([]);
  const [tasks, setTasks] = useState<WorkTask[]>([]);
  const [noteTitle, setNoteTitle] = useState("");
  const [taskTitle, setTaskTitle] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    fetch("/api/auth-me").then((r) => r.ok ? r.json() : null).then((u) => {
      if (!u) router.push("/login");
      else if (u.role !== "student") router.push(`/${u.role}/dashboard`);
      else setMe(u);
    });
  }, [router]);

  async function load() {
    setLoading(true);
    setError("");
    const [notesRes, tasksRes] = await Promise.all([
      fetch("/api/work/notes"),
      fetch("/api/work/tasks"),
    ]);
    if (!notesRes.ok || !tasksRes.ok) {
      setError("Could not load your notes and tasks.");
    } else {
      setNotes(await notesRes.json());
      setTasks(await tasksRes.json());
    }
    setLoading(false);
  }

  useEffect(() => { if (me) load(); }, [me]);

  async function createNote() {
    if (!noteTitle.trim()) return;
    const res = await fetch("/api/work/notes", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: noteTitle.trim(), visibility: "personal" }),
    });
    if (res.ok) { setNoteTitle(""); load(); }
  }

  async function createTask() {
    if (!taskTitle.trim()) return;
    const res = await fetch("/api/work/tasks", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title: taskTitle.trim(), priority: "medium" }),
    });
    if (res.ok) { setTaskTitle(""); load(); }
  }

  async function completeTask(task: WorkTask) {
    await fetch(`/api/work/tasks/${task.id}`, {
      method: "PATCH", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ status: task.status === "completed" ? "pending" : "completed" }),
    });
    load();
  }

  if (!me) return null;

  return (
    <Layout role={me.role} name={me.fullName}>
      <div className="mb-6">
        <h1 className="text-2xl font-bold">Notes &amp; Tasks</h1>
        <p className="mt-1 text-sm text-gray-500">Keep private study notes and manage your learning tasks.</p>
      </div>
      {error && <div role="alert" className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
      {loading ? (
        <p className="text-sm text-gray-500">Loading…</p>
      ) : (
        <div className="grid gap-6 md:grid-cols-2">
          <section className="rounded-xl border border-gray-200 bg-white p-5" aria-labelledby="notes-heading">
            <h2 id="notes-heading" className="mb-4 font-semibold">Study notes</h2>
            <div className="mb-4 flex gap-2">
              <input value={noteTitle} onChange={(e) => setNoteTitle(e.target.value)} placeholder="New note title" className="min-w-0 flex-1 rounded border px-3 py-2 text-sm" />
              <button type="button" onClick={createNote} className="rounded bg-brand-600 px-3 py-2 text-sm text-white">Add</button>
            </div>
            {notes.length === 0 ? <p className="text-sm text-gray-500">No notes yet.</p> : (
              <ul className="space-y-2">
                {notes.map((note) => <li key={note.id} className="rounded border p-3"><p className="font-medium">{note.title}</p>{note.content && <p className="mt-1 text-sm text-gray-600">{note.content}</p>}</li>)}
              </ul>
            )}
          </section>
          <section className="rounded-xl border border-gray-200 bg-white p-5" aria-labelledby="tasks-heading">
            <h2 id="tasks-heading" className="mb-4 font-semibold">Tasks</h2>
            <div className="mb-4 flex gap-2">
              <input value={taskTitle} onChange={(e) => setTaskTitle(e.target.value)} placeholder="New task" className="min-w-0 flex-1 rounded border px-3 py-2 text-sm" />
              <button type="button" onClick={createTask} className="rounded bg-brand-600 px-3 py-2 text-sm text-white">Add</button>
            </div>
            {tasks.length === 0 ? <p className="text-sm text-gray-500">No tasks yet.</p> : (
              <ul className="space-y-2">
                {tasks.map((task) => <li key={task.id} className="flex items-center gap-3 rounded border p-3"><input type="checkbox" checked={task.status === "completed"} onChange={() => completeTask(task)} aria-label={`Mark ${task.title} ${task.status === "completed" ? "pending" : "completed"}`} /><span className={task.status === "completed" ? "line-through text-gray-400" : "text-sm"}>{task.title}</span></li>)}
              </ul>
            )}
          </section>
        </div>
      )}
    </Layout>
  );
}
