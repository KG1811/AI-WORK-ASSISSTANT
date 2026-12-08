import { useEffect, useState } from "react";
import { Check, X } from "lucide-react";
import { apiRequest } from "../lib/api";

interface ApprovalCenterProps {
  onChanged?: () => void;
}

export function ApprovalCenter({ onChanged }: ApprovalCenterProps) {
  const [approvals, setApprovals] = useState<any[]>([]);
  const [filter, setFilter] = useState("all");

  async function load() {
    const query = filter === "all" ? "" : `?status=${filter}`;
    setApprovals(await apiRequest<any[]>(`/approvals${query}`));
  }

  useEffect(() => {
    load();
  }, [filter]);

  async function handleApprove(id: number) {
    await apiRequest(`/approvals/${id}/approve`, { method: "POST" });
    await load();
    onChanged?.();
  }

  async function handleReject(id: number) {
    await apiRequest(`/approvals/${id}/reject`, { method: "POST" });
    await load();
    onChanged?.();
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Approval Center</h2>
          <p className="text-sm text-slate-500">Human-in-the-loop review before AI actions or external syncs execute</p>
        </div>
        <select
          value={filter}
          onChange={(e) => setFilter(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
        >
          <option value="all">All Statuses</option>
          <option value="pending">Pending</option>
          <option value="completed">Completed</option>
          <option value="rejected">Rejected</option>
          <option value="failed">Failed</option>
        </select>
      </div>

      <div className="space-y-3">
        {approvals.length === 0 ? (
          <div className="bg-white p-6 rounded-xl border border-slate-200 text-sm text-slate-500">
            No approvals matching this filter.
          </div>
        ) : (
          approvals.map((a) => (
            <div key={a.id} className="bg-white rounded-xl border border-slate-200 p-5 flex items-start justify-between gap-4">
              <div className="space-y-1">
                <div className="flex items-center gap-2">
                  <span className="text-xs uppercase font-semibold px-2 py-0.5 rounded bg-slate-100 text-slate-700">
                    {a.action_type}
                  </span>
                  <span className={`text-xs uppercase font-semibold px-2 py-0.5 rounded ${
                    a.status === "pending" ? "bg-amber-100 text-amber-800" :
                    a.status === "completed" ? "bg-emerald-100 text-emerald-800" :
                    a.status === "rejected" ? "bg-slate-200 text-slate-700" :
                    "bg-rose-100 text-rose-800"
                  }`}>
                    {a.status}
                  </span>
                </div>
                <h3 className="font-semibold text-slate-900">{a.title}</h3>
                {a.description && <p className="text-sm text-slate-600">{a.description}</p>}
                {a.error_message && <p className="text-xs text-rose-600">Error: {a.error_message}</p>}
              </div>

              {a.status === "pending" && (
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    onClick={() => handleApprove(a.id)}
                    className="flex items-center gap-1 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-700 text-white rounded-lg text-xs font-medium"
                  >
                    <Check className="w-3.5 h-3.5" /> Approve & Execute
                  </button>
                  <button
                    onClick={() => handleReject(a.id)}
                    className="flex items-center gap-1 px-3 py-1.5 bg-rose-50 hover:bg-rose-100 text-rose-700 rounded-lg text-xs font-medium"
                  >
                    <X className="w-3.5 h-3.5" /> Reject
                  </button>
                </div>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  );
}
