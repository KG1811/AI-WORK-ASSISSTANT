import { useEffect, useState } from "react";
import { Sidebar, NavPage } from "./components/Sidebar";
import { apiRequest, getToken, setToken } from "./lib/api";
import { Login } from "./pages/Login";
import { Dashboard } from "./pages/Dashboard";
import { EmailAssistant } from "./pages/EmailAssistant";
import { Tasks } from "./pages/Tasks";
import { Notes } from "./pages/Notes";
import { Meetings } from "./pages/Meetings";
import { Documents } from "./pages/Documents";
import { FollowUps } from "./pages/FollowUps";
import { ApprovalCenter } from "./pages/ApprovalCenter";
import { Integrations } from "./pages/Integrations";
import { ActivityLogs } from "./pages/ActivityLogs";
import { Settings } from "./pages/Settings";

export function App() {
  const [authed, setAuthed] = useState(Boolean(getToken()));
  const [page, setPage] = useState<NavPage>("dashboard");
  const [pendingApprovals, setPendingApprovals] = useState(0);

  async function refreshApprovalsCount() {
    if (!getToken()) return;
    try {
      const list = await apiRequest<any[]>("/approvals?status=pending");
      setPendingApprovals(list.length);
    } catch {
      // ignore
    }
  }

  useEffect(() => {
    if (authed) {
      refreshApprovalsCount();
    }
  }, [authed, page]);

  if (!authed) {
    return <Login onSuccess={() => setAuthed(true)} />;
  }

  return (
    <div className="flex min-h-screen bg-slate-50">
      <Sidebar
        activePage={page}
        onSelect={setPage}
        pendingApprovals={pendingApprovals}
        onLogout={() => {
          setToken(null);
          setAuthed(false);
        }}
      />
      <main className="flex-1 p-6 lg:p-8 overflow-y-auto">
        {page === "dashboard" && <Dashboard />}
        {page === "emails" && <EmailAssistant />}
        {page === "tasks" && <Tasks />}
        {page === "notes" && <Notes />}
        {page === "meetings" && <Meetings />}
        {page === "documents" && <Documents />}
        {page === "followups" && <FollowUps />}
        {page === "approvals" && <ApprovalCenter onChanged={refreshApprovalsCount} />}
        {page === "integrations" && <Integrations />}
        {page === "logs" && <ActivityLogs />}
        {page === "settings" && <Settings />}
      </main>
    </div>
  );
}

export default App;
