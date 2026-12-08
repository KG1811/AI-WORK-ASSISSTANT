import { useEffect, useState } from "react";
import { Plus, Sparkles, Pin, Trash2 } from "lucide-react";
import { apiRequest } from "../lib/api";

export function Notes() {
  const [notes, setNotes] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [category, setCategory] = useState("general");

  async function loadNotes() {
    setNotes(await apiRequest<any[]>("/notes"));
  }

  useEffect(() => {
    loadNotes();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim() || !content.trim()) return;
    await apiRequest("/notes", {
      method: "POST",
      body: JSON.stringify({ title, content, category }),
    });
    setTitle("");
    setContent("");
    loadNotes();
  }

  async function handleSummarize(id: number) {
    await apiRequest(`/notes/${id}/summarize`, { method: "POST" });
    loadNotes();
  }

  async function togglePin(note: any) {
    await apiRequest(`/notes/${note.id}`, {
      method: "PATCH",
      body: JSON.stringify({ is_pinned: !note.is_pinned }),
    });
    loadNotes();
  }

  async function handleDelete(id: number) {
    await apiRequest(`/notes/${id}`, { method: "DELETE" });
    loadNotes();
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Notes</h2>
        <p className="text-sm text-slate-500">Create, pin, and summarize workspace notes</p>
      </div>

      <form onSubmit={handleCreate} className="bg-white p-4 rounded-xl border border-slate-200 space-y-3">
        <div className="flex gap-3">
          <input
            type="text"
            placeholder="Note title..."
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <input
            type="text"
            placeholder="Category"
            value={category}
            onChange={(e) => setCategory(e.target.value)}
            className="w-40 px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <textarea
          rows={3}
          placeholder="Write your note..."
          value={content}
          onChange={(e) => setContent(e.target.value)}
          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
        />
        <button
          type="submit"
          className="flex items-center gap-1.5 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Save Note
        </button>
      </form>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {notes.map((n) => (
          <div key={n.id} className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs uppercase font-semibold text-indigo-600">{n.category}</span>
                <h3 className="font-bold text-slate-900">{n.title}</h3>
              </div>
              <div className="flex items-center gap-1.5">
                <button onClick={() => togglePin(n)} className={`p-1.5 rounded ${n.is_pinned ? "text-amber-500" : "text-slate-400"}`}>
                  <Pin className="w-4 h-4" />
                </button>
                <button onClick={() => handleSummarize(n.id)} className="p-1.5 text-indigo-600 hover:bg-indigo-50 rounded" title="AI Summarize">
                  <Sparkles className="w-4 h-4" />
                </button>
                <button onClick={() => handleDelete(n.id)} className="p-1.5 text-slate-400 hover:text-red-600 rounded">
                  <Trash2 className="w-4 h-4" />
                </button>
              </div>
            </div>
            <p className="text-sm text-slate-700 whitespace-pre-wrap">{n.content}</p>
            {n.ai_summary && (
              <div className="p-3 bg-indigo-50 rounded-lg text-xs text-indigo-900">
                <span className="font-semibold">AI Summary: </span>{n.ai_summary}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
