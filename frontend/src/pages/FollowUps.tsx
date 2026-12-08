import { useEffect, useState } from "react";
import { CheckCircle } from "lucide-react";
import { apiRequest } from "../lib/api";

export function FollowUps() {
  const [items, setItems] = useState<any[]>([]);

  async function load() {
    setItems(await apiRequest<any[]>("/followups"));
  }

  useEffect(() => {
    load();
  }, []);

  async function complete(id: number) {
    await apiRequest(`/followups/${id}/complete`, { method: "PATCH" });
    load();
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Follow-ups</h2>
        <p className="text-sm text-slate-500">Track reminders and follow-ups from emails, meetings, and documents</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
        {items.map((f) => (
          <div key={f.id} className="p-4 flex items-center justify-between">
            <div>
              <p className={`text-sm font-medium ${f.status === "completed" ? "line-through text-slate-400" : "text-slate-900"}`}>
                {f.title}
              </p>
              <p className="text-xs text-slate-500">Source: {f.source_type} · Status: {f.status}</p>
            </div>
            {f.status !== "completed" && (
              <button
                onClick={() => complete(f.id)}
                className="flex items-center gap-1.5 px-3 py-1.5 bg-emerald-50 hover:bg-emerald-100 text-emerald-700 rounded-lg text-xs font-medium"
              >
                <CheckCircle className="w-3.5 h-3.5" /> Mark Complete
              </button>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
