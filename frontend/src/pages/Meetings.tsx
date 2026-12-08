import { useEffect, useState } from "react";
import { Sparkles, Plus } from "lucide-react";
import { apiRequest } from "../lib/api";

export function Meetings() {
  const [meetings, setMeetings] = useState<any[]>([]);
  const [title, setTitle] = useState("");
  const [transcript, setTranscript] = useState("");
  const [provider, setProvider] = useState("teams");
  const [notice, setNotice] = useState("");

  async function loadMeetings() {
    setMeetings(await apiRequest<any[]>("/meetings"));
  }

  useEffect(() => {
    loadMeetings();
  }, []);

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    if (!title.trim()) return;
    await apiRequest("/meetings", {
      method: "POST",
      body: JSON.stringify({ title, provider, transcript_text: transcript }),
    });
    setTitle("");
    setTranscript("");
    loadMeetings();
  }

  async function handleProcess(id: number) {
    await apiRequest(`/meetings/${id}/process`, { method: "POST" });
    setNotice("Meeting processed! Action items and follow-ups queued in Approval Center.");
    loadMeetings();
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Meeting Assistant</h2>
        <p className="text-sm text-slate-500">Teams, Google Meet, Zoom & manual transcript/audio processing</p>
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-800 text-sm">
          {notice}
        </div>
      )}

      <form onSubmit={handleCreate} className="bg-white p-4 rounded-xl border border-slate-200 space-y-3">
        <div className="flex gap-3">
          <input
            type="text"
            placeholder="Meeting title..."
            value={title}
            onChange={(e) => setTitle(e.target.value)}
            className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <select
            value={provider}
            onChange={(e) => setProvider(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          >
            <option value="teams">Microsoft Teams</option>
            <option value="google_meet">Google Meet</option>
            <option value="zoom">Zoom</option>
            <option value="manual">Manual</option>
          </select>
        </div>
        <textarea
          rows={3}
          placeholder="Paste meeting transcript (optional)..."
          value={transcript}
          onChange={(e) => setTranscript(e.target.value)}
          className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
        />
        <button
          type="submit"
          className="flex items-center gap-1.5 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium"
        >
          <Plus className="w-4 h-4" /> Add Meeting
        </button>
      </form>

      <div className="space-y-4">
        {meetings.map((m) => (
          <div key={m.id} className="bg-white rounded-xl border border-slate-200 p-5 space-y-3">
            <div className="flex items-start justify-between">
              <div>
                <span className="text-xs uppercase font-semibold text-purple-600">{m.provider}</span>
                <h3 className="text-lg font-bold text-slate-900">{m.title}</h3>
                <p className="text-xs text-slate-500">{new Date(m.scheduled_at).toLocaleString()}</p>
              </div>
              <button
                onClick={() => handleProcess(m.id)}
                className="flex items-center gap-1.5 px-3 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-xs font-medium"
              >
                <Sparkles className="w-3.5 h-3.5" /> Process Transcript
              </button>
            </div>
            {m.ai_summary && (
              <div className="p-4 bg-slate-50 rounded-lg space-y-2 text-sm">
                <p className="font-medium text-slate-900">{m.ai_summary}</p>
                {m.decisions?.length > 0 && (
                  <div>
                    <p className="text-xs font-semibold text-slate-600">Decisions:</p>
                    <ul className="list-disc list-inside text-slate-700">
                      {m.decisions.map((d: string, i: number) => <li key={i}>{d}</li>)}
                    </ul>
                  </div>
                )}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
