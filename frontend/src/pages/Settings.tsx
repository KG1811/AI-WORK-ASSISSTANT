import { useEffect, useState } from "react";
import { apiRequest } from "../lib/api";

export function Settings() {
  const [settings, setSettings] = useState<any>(null);
  const [notice, setNotice] = useState("");

  useEffect(() => {
    apiRequest("/settings").then(setSettings);
  }, []);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    await apiRequest("/settings", {
      method: "PATCH",
      body: JSON.stringify(settings),
    });
    setNotice("Settings saved.");
  }

  if (!settings) return <div className="p-6 text-slate-500">Loading settings...</div>;

  return (
    <div className="space-y-6 max-w-2xl">
      <div>
        <h2 className="text-2xl font-bold text-slate-900">Settings</h2>
        <p className="text-sm text-slate-500">Configure AI model, data retention, and notification preferences</p>
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm">
          {notice}
        </div>
      )}

      <form onSubmit={handleSave} className="bg-white rounded-xl border border-slate-200 p-6 space-y-4">
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">LLM Model</label>
          <input
            type="text"
            value={settings.llm_model}
            onChange={(e) => setSettings({ ...settings, llm_model: e.target.value })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <div>
          <label className="block text-sm font-medium text-slate-700 mb-1">Data Retention (Days)</label>
          <input
            type="number"
            value={settings.retention_days}
            onChange={(e) => setSettings({ ...settings, retention_days: Number(e.target.value) })}
            className="w-full px-3 py-2 border border-slate-300 rounded-lg text-sm"
          />
        </div>
        <label className="flex items-center gap-2 text-sm text-slate-700">
          <input
            type="checkbox"
            checked={settings.auto_extract_tasks}
            onChange={(e) => setSettings({ ...settings, auto_extract_tasks: e.target.checked })}
            className="w-4 h-4 accent-indigo-600"
          />
          Auto-extract suggested tasks (always requires Approval Center review)
        </label>
        <button type="submit" className="px-4 py-2 bg-indigo-600 text-white rounded-lg text-sm font-medium">
          Save Preferences
        </button>
      </form>
    </div>
  );
}
