import { useEffect, useState } from "react";
import { Upload, MessageSquare, UploadCloud } from "lucide-react";
import { apiRequest } from "../lib/api";

export function Documents() {
  const [docs, setDocs] = useState<any[]>([]);
  const [selected, setSelected] = useState<any>(null);
  const [question, setQuestion] = useState("");
  const [qaResult, setQaResult] = useState<any>(null);
  const [notice, setNotice] = useState("");

  async function loadDocs() {
    const data = await apiRequest<any[]>("/documents");
    setDocs(data);
    if (data.length > 0 && !selected) setSelected(data[0]);
  }

  useEffect(() => {
    loadDocs();
  }, []);

  async function handleUpload(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    const formData = new FormData();
    formData.append("file", file);
    const uploaded = await apiRequest<any>("/documents/upload", {
      method: "POST",
      body: formData,
    });
    setNotice(`Uploaded '${uploaded.filename}' (${uploaded.page_count} pages, method: ${uploaded.extraction_method}).`);
    await loadDocs();
    setSelected(uploaded);
  }

  async function handleAsk(e: React.FormEvent) {
    e.preventDefault();
    if (!selected || !question.trim()) return;
    const res = await apiRequest(`/documents/${selected.id}/ask`, {
      method: "POST",
      body: JSON.stringify({ question }),
    });
    setQaResult(res);
  }

  async function requestAstaltySync(id: number) {
    await apiRequest(`/documents/${id}/request-astalty-sync`, { method: "POST" });
    setNotice("Document Astalty sync queued in Approval Center.");
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-slate-900">Document Intelligence</h2>
          <p className="text-sm text-slate-500">PDF upload, PyMuPDF + OCR extraction, and grounded Q&A</p>
        </div>
        <label className="flex items-center gap-2 px-4 py-2 bg-indigo-600 hover:bg-indigo-700 text-white rounded-lg text-sm font-medium cursor-pointer">
          <Upload className="w-4 h-4" /> Upload PDF
          <input type="file" accept=".pdf" onChange={handleUpload} className="hidden" />
        </label>
      </div>

      {notice && (
        <div className="p-3 rounded-lg bg-indigo-50 border border-indigo-200 text-indigo-800 text-sm">
          {notice}
        </div>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        <div className="bg-white rounded-xl border border-slate-200 divide-y divide-slate-100">
          {docs.length === 0 ? (
            <p className="p-4 text-sm text-slate-500">No PDFs uploaded yet.</p>
          ) : (
            docs.map((d) => (
              <button
                key={d.id}
                onClick={() => { setSelected(d); setQaResult(null); }}
                className={`w-full text-left p-4 hover:bg-slate-50 ${selected?.id === d.id ? "bg-indigo-50/60" : ""}`}
              >
                <p className="font-semibold text-sm text-slate-900 truncate">{d.filename}</p>
                <p className="text-xs text-slate-500 mt-0.5">{d.page_count} pages · {d.extraction_method}</p>
              </button>
            ))
          )}
        </div>

        <div className="lg:col-span-2 bg-white rounded-xl border border-slate-200 p-6 space-y-4">
          {!selected ? (
            <p className="text-sm text-slate-500">Upload or select a PDF document.</p>
          ) : (
            <>
              <div className="flex items-center justify-between">
                <h3 className="text-lg font-bold text-slate-900">{selected.filename}</h3>
                <button
                  onClick={() => requestAstaltySync(selected.id)}
                  className="flex items-center gap-1.5 px-3 py-1.5 bg-slate-100 hover:bg-slate-200 text-slate-700 rounded-lg text-xs font-medium"
                >
                  <UploadCloud className="w-3.5 h-3.5" /> Sync Astalty
                </button>
              </div>
              {selected.ai_summary && (
                <div className="p-4 bg-slate-50 rounded-lg text-sm text-slate-700">
                  <p className="text-xs font-semibold uppercase text-slate-500 mb-1">AI Summary</p>
                  {selected.ai_summary}
                </div>
              )}
              <form onSubmit={handleAsk} className="flex gap-2">
                <input
                  type="text"
                  placeholder="Ask a grounded question about this document..."
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  className="flex-1 px-3 py-2 border border-slate-300 rounded-lg text-sm"
                />
                <button
                  type="submit"
                  className="flex items-center gap-1.5 px-4 py-2 bg-slate-900 text-white rounded-lg text-sm font-medium"
                >
                  <MessageSquare className="w-4 h-4" /> Ask
                </button>
              </form>
              {qaResult && (
                <div className="p-4 bg-indigo-50 border border-indigo-100 rounded-lg text-sm space-y-1">
                  <p className="text-slate-900 whitespace-pre-wrap">{qaResult.answer}</p>
                  {qaResult.page_references?.length > 0 && (
                    <p className="text-xs text-indigo-700 font-medium">
                      Page references: {qaResult.page_references.join(", ")}
                    </p>
                  )}
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
