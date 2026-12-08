import { useEffect, useState } from "react";
import { Plus, Trash2, UploadCloud } from "lucide-react";
import { apiRequest } from "../lib/api";

export function Tasks() {
  const [tasks, setTasks] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [priority, setPriority] = useState("medium");
  const [notice, setNotice] = useState("");

  async function loadTasks() {
    const data = await apiRequest<any[]>("/tasks");
    setTasks(data);
  }

  useEffect(() => {
    loadTasks();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    await apiRequest("/tasks", {
      method: "POST",
      body: JSON.stringify({ title, priority }),
    });
    setTitle("");
    loadTasks();
  }

  async function toggleStatus(task: any) {
    const next = task.status === "completed" ? "pending" : "completed";
    await apiRequest(`/tasks/${task.id}`, {
      method: "PATCH",
      body: JSON.stringify({ status: next }),
    });
    loadTasks();
  }

  async function handleDelete(id: number) {
    await apiRequest(`/tasks/${id}`, { method: "DELETE" });
    loadTasks();
  }

  async function requestAstaltySync(id: number) {
    await apiRequest(`/tasks/${id}/request-astalty-sync`, { method: "POST" });
    setNotice("Astalty sync request sent to Approval Center.");
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Task Management</h2>
        <p className="text-sm text-slate-500">Manage local tasks and human-approved Astalty sync</p>
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-800 text-sm">
          {notice}
        </div>
      )}

      <form onSubmit={handleCreate} className="flex gap-3 bg-white p-4 rounded-xl border border-slate-200">
        <input
          type="text"
          placeholder="New task title..."
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm"
        />
        <select
          value={priority}
          onChange={(e) => setPriority(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
        >
          <option value="low">Low</option>
          <option value="medium">Medium</option>
          <option value="high">High</option>
          <option value="urgent">Urgent</option>
        </select>
        <button
          type="submit"
          className="flex items-center gap-1.5 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Add Task
        </button>
      </form>

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {tasks.map((t) => (
          <div key={t.id} className="p-4 flex items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <input
                type="checkbox"
                checked={t.status === "completed"}
                onChange={() => toggleStatus(t)}
                className="w-4 h-4 accent-indigo-600"
              />
              <div>
                <p className={`text-sm font-medium ${t.status === "completed" ? "line-through text-slate-400" : "text-slate-900"}`}>
                  {t.title}
                </p>
                <div className="flex items-center gap-2 text-xs text-slate-500 mt-0.5">
                  <span className="uppercase">{t.priority}</span>
                  <span>·</span>
                  <span>Source: {t.source_type}</span>
                  {t.astalty_external_id && (
                    <span className="px-2 py-0.5 rounded bg-emerald-100 text-emerald-700 font-medium">
                      Astalty: {t.astalty_external_id}
                    </span>
                  )}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button
                onClick={() => requestAstaltySync(t.id)}
                className="flex items-center gap-1 px-3 py-1.5 text-xs font-medium bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg"
              >
                <UploadCloud className="w-3.5 h-3.5" /> Sync Astalty
              </button>
              <button
                onClick={() => handleDelete(t.id)}
                className="p-1.5 text-slate-400 hover:text-red-600"
              >
                <Trash2 className="w-4 h-4" />
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
