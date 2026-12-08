import { useEffect, useState } from "react";
import { apiRequest } from "../lib/api";

export function Integrations() {
  const [status, setStatus] = useState<any>(null);
  const [history, setHistory] = useState<any[]>([]);
  const [mode, setMode] = useState("mock");
  const [baseUrl, setBaseUrl] = useState("");
  const [apiKey, setApiKey] = useState("");
  const [notice, setNotice] = useState("");

  async function load() {
    setStatus(await apiRequest("/integrations/status"));
    setHistory(await apiRequest<any[]>("/integrations/astalty/sync-history"));
  }

  useEffect(() => {
    load();
  }, []);

  async function saveAstalty(e: React.FormEvent) {
    e.preventDefault();
    await apiRequest("/integrations/astalty/config", {
      method: "POST",
      body: JSON.stringify({ mode, enabled: true, base_url: baseUrl || null, api_key: apiKey || null }),
    });
    setNotice("Astalty configuration updated.");
    load();
  }

  if (!status) return <div className="p-6 text-slate-500">Loading integrations...</div>;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Integrations</h2>
        <p className="text-sm text-slate-500">Provider connectors, OAuth status, and Astalty sync configuration</p>
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-800 text-sm">
          {notice}
        </div>
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {Object.entries(status).map(([key, val]: [string, any]) => (
          <div key={key} className="bg-white rounded-xl border border-slate-200 p-5 space-y-2">
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-slate-900 uppercase text-sm">{key.replace("_", " ")}</h3>
              <span className={`text-xs px-2 py-0.5 rounded font-medium ${
                val.connected ? "bg-emerald-100 text-emerald-700" : "bg-amber-100 text-amber-800"
              }`}>
                {val.mode === "mock" ? "Mock Mode" : val.connected ? "Connected" : "Not Connected"}
              </span>
            </div>
            <p className="text-xs text-slate-600">{val.message}</p>
          </div>
        ))}
      </div>

      <form onSubmit={saveAstalty} className="bg-white rounded-xl border border-slate-200 p-5 space-y-4">
        <h3 className="font-bold text-slate-900">Astalty Connector Settings</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
          <select value={mode} onChange={(e) => setMode(e.target.value)} className="px-3 py-2 border border-slate-300 rounded-lg text-sm">
            <option value="mock">Mock Mode (Demo)</option>
            <option value="live">Live API Mode</option>
          </select>
          <input
            type="text"
            placeholder="Astalty Base URL (Live)"
            value={baseUrl}
            onChange={(e) => setBaseUrl(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
          <input
            type="password"
            placeholder="Astalty API Key (Live)"
            value={apiKey}
            onChange={(e) => setApiKey(e.target.value)}
            className="px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <button type="submit" className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium">
          Save Astalty Config
        </button>
      </form>

      <div className="bg-white rounded-xl border border-slate-200 p-5">
        <h3 className="font-bold text-slate-900 mb-3">Astalty Sync History</h3>
        {history.length === 0 ? (
          <p className="text-sm text-slate-500">No sync jobs recorded yet.</p>
        ) : (
          <div className="divide-y divide-slate-100 text-sm">
            {history.map((h) => (
              <div key={h.id} className="py-2.5 flex items-center justify-between">
                <div>
                  <span className="font-medium">{h.entity_type} #{h.entity_id}</span>
                  <span className="text-slate-400 mx-2">→</span>
                  <span className="text-slate-600">{h.external_id || "N/A"}</span>
                  {h.is_simulated && <span className="ml-2 text-xs px-1.5 py-0.5 bg-amber-100 text-amber-800 rounded">SIMULATED</span>}
                </div>
                <span className="text-xs uppercase font-semibold text-slate-600">{h.status}</span>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
