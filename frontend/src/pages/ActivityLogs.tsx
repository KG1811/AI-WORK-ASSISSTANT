import { useEffect, useState } from "react";
import { apiRequest } from "../lib/api";

export function ActivityLogs() {
  const [logs, setLogs] = useState<any[]>([]);

  useEffect(() => {
    apiRequest<any[]>("/audit-logs").then(setLogs);
  }, []);

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Activity & Audit Logs</h2>
        <p className="text-sm text-slate-500">Immutable trail of AI actions, approvals, and system events</p>
      </div>

      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden">
        <table className="w-full text-sm text-left">
          <thead className="bg-slate-50 border-b border-slate-200 text-xs uppercase text-slate-500">
            <tr>
              <th className="px-4 py-3">Action</th>
              <th className="px-4 py-3">Entity</th>
              <th className="px-4 py-3">Details</th>
              <th className="px-4 py-3">Timestamp</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-100">
            {logs.map((l) => (
              <tr key={l.id}>
                <td className="px-4 py-3 font-medium text-slate-900">{l.action}</td>
                <td className="px-4 py-3 text-slate-600">{l.entity_type} {l.entity_id ? `#${l.entity_id}` : ""}</td>
                <td className="px-4 py-3 text-xs text-slate-500 font-mono">{JSON.stringify(l.details)}</td>
                <td className="px-4 py-3 text-xs text-slate-400">{new Date(l.created_at).toLocaleString()}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
