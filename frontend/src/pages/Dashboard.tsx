import { useEffect, useState } from "react";
import { Mail, CheckSquare, Video, ShieldCheck, FileText, Clock } from "lucide-react";
import { apiRequest } from "../lib/api";

export function Dashboard() {
  const [metrics, setMetrics] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest("/dashboard/metrics")
      .then(setMetrics)
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <div className="p-6 text-slate-500">Loading dashboard metrics...</div>;
  if (!metrics) return <div className="p-6 text-red-600">Failed to load metrics.</div>;

  const cards = [
    { label: "Emails Processed", value: `${metrics.emails_processed} / ${metrics.emails_total}`, sub: `${metrics.emails_important} important`, icon: Mail, color: "text-blue-600 bg-blue-50" },
    { label: "Pending Tasks", value: metrics.tasks_pending, sub: `${metrics.tasks_completed} completed · ${metrics.tasks_overdue} overdue`, icon: CheckSquare, color: "text-emerald-600 bg-emerald-50" },
    { label: "Pending Approvals", value: metrics.pending_approvals, sub: "Human review required", icon: ShieldCheck, color: "text-amber-600 bg-amber-50" },
    { label: "Meetings", value: metrics.upcoming_meetings, sub: "Transcripts & summaries", icon: Video, color: "text-purple-600 bg-purple-50" },
    { label: "Documents", value: metrics.uploaded_documents, sub: "PDFs indexed", icon: FileText, color: "text-indigo-600 bg-indigo-50" },
    { label: "Follow-ups", value: metrics.upcoming_followups, sub: "Pending reminders", icon: Clock, color: "text-rose-600 bg-rose-50" },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Executive Dashboard</h2>
        <p className="text-sm text-slate-500">Real-time database metrics across your workspace</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {cards.map((c) => {
          const Icon = c.icon;
          return (
            <div key={c.label} className="bg-white rounded-xl border border-slate-200 p-5 flex items-start justify-between">
              <div>
                <p className="text-sm font-medium text-slate-500">{c.label}</p>
                <p className="text-2xl font-bold text-slate-900 mt-1">{c.value}</p>
                <p className="text-xs text-slate-400 mt-1">{c.sub}</p>
              </div>
              <div className={`p-2.5 rounded-lg ${c.color}`}>
                <Icon className="w-5 h-5" />
              </div>
            </div>
          );
        })}
      </div>

      <div className="bg-white rounded-xl border border-slate-200 p-5">
        <h3 className="text-base font-semibold text-slate-900 mb-4">Recent AI & System Activity</h3>
        {metrics.recent_activity.length === 0 ? (
          <p className="text-sm text-slate-500">No recent activity.</p>
        ) : (
          <div className="divide-y divide-slate-100">
            {metrics.recent_activity.map((a: any) => (
              <div key={a.id} className="py-3 flex items-center justify-between text-sm">
                <div>
                  <span className="font-medium text-slate-800">{a.action}</span>
                  <span className="text-slate-400 mx-2">·</span>
                  <span className="text-slate-500">{a.entity_type}</span>
                </div>
                <span className="text-xs text-slate-400">
                  {new Date(a.created_at).toLocaleString()}
                </span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
