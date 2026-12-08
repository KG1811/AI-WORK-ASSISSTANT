import { useEffect, useState } from "react";
import { Sparkles, Send } from "lucide-react";
import { apiRequest } from "../lib/api";

export function EmailAssistant() {
  const [emails, setEmails] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [search, setSearch] = useState("");
  const [processing, setProcessing] = useState(false);
  const [notice, setNotice] = useState("");

  async function loadEmails() {
    const data = await apiRequest<any[]>(`/emails?search=${encodeURIComponent(search)}`);
    setEmails(data);
    if (data.length > 0 && !selected) setSelected(data[0]);
  }

  useEffect(() => {
    loadEmails();
  }, [search]);

  async function handleProcess(id: number) {
    setProcessing(true);
    setNotice("");
    try {
      const updated = await apiRequest<any>(`/emails/${id}/process`, { method: "POST" });
      setSelected(updated);
      setEmails((prev) => prev.map((e) => (e.id === id ? updated : e)));
      setNotice("Email processed with AI. Extracted action items sent to Approval Center.");
    } finally {
      setProcessing(false);
    }
  }

  async function handleRequestDraft(id: number, replyBody: string) {
    await apiRequest(`/emails/${id}/request-draft`, {
      method: "POST",
      body: JSON.stringify({ reply_body: replyBody }),
    });
    setNotice("Draft creation queued in Approval Center. Emails are never auto-sent.");
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Email Assistant</h2>
          <p className="text-sm text-slate-500">Gmail & Outlook adapters with LangGraph processing</p>
        </div>
        <input
          type="text"
          placeholder="Search emails..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
          className="px-3 py-2 border border-slate-300 rounded-lg text-sm w-64"
        />
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-800 text-sm">
          {notice}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
          {emails.map((email) => (
            <button
              key={email.id}
              onClick={() => setSelected(email)}
              className={`w-full text-left p-4 hover:bg-slate-50 transition ${
                selected?.id === email.id ? "bg-indigo-50/60" : ""
              }`}
            >
              <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                <span className="uppercase font-semibold">{email.provider}</span>
                {email.is_important && (
                  <span className="px-2 py-0.5 rounded bg-rose-100 text-rose-700 font-medium">Important</span>
                )}
              </div>
              <p className="font-semibold text-sm text-slate-900 truncate">{email.subject}</p>
              <p className="text-xs text-slate-500 truncate mt-0.5">{email.sender}</p>
            </button>
          ))}
        </div>

        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6">
          {!selected ? (
            <p className="text-sm text-slate-500">Select an email to inspect.</p>
          ) : (
            <div className="space-y-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h3 className="text-lg font-bold text-slate-900">{selected.subject}</h3>
                  <p className="text-sm text-slate-500">From: {selected.sender}</p>
                </div>
                <button
                  onClick={() => handleProcess(selected.id)}
                  disabled={processing}
                  className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium disabled:opacity-50"
                >
                  <Sparkles className="w-4 h-4" />
                  {processing ? "Processing..." : "Process with AI"}
                </button>
              </div>

              <div className="p-4 bg-slate-50 rounded-lg text-sm text-slate-700 whitespace-pre-wrap">
                {selected.body}
              </div>

              {selected.ai_summary && (
                <div className="p-4 bg-indigo-50/50 border border-indigo-100 rounded-lg space-y-2">
                  <p className="text-xs font-semibold uppercase text-indigo-700">AI Summary</p>
                  <p className="text-sm text-slate-800">{selected.ai_summary}</p>
                  {selected.ai_action_items?.length > 0 && (
                    <div>
                      <p className="text-xs font-semibold text-slate-700 mt-2">Action Items:</p>
                      <ul className="list-disc list-inside text-sm text-slate-700">
                        {selected.ai_action_items.map((a: string, i: number) => (
                          <li key={i}>{a}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}

              {selected.suggested_reply && (
                <div className="space-y-2">
                  <p className="text-xs font-semibold uppercase text-slate-600">Suggested Reply (Requires Approval)</p>
                  <textarea
                    rows={4}
                    defaultValue={selected.suggested_reply}
                    id="reply-box"
                    className="w-full p-3 border border-slate-300 rounded-lg text-sm"
                  />
                  <button
                    onClick={() => {
                      const val = (document.getElementById("reply-box") as HTMLTextAreaElement)?.value || selected.suggested_reply;
                      handleRequestDraft(selected.id, val);
                    }}
                    className="flex items-center gap-2 px-4 py-2 bg-slate-900 hover:bg-slate-800 text-white rounded-lg text-sm font-medium"
                  >
                    <Send className="w-4 h-4" />
                    Request Draft Approval
                  </button>
                </div>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
