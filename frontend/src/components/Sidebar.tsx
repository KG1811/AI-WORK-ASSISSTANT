import {
  LayoutDashboard,
  Mail,
  CheckSquare,
  StickyNote,
  Video,
  FileText,
  Clock,
  ShieldCheck,
  Plug,
  Activity,
  Settings,
  LogOut,
  Bot,
} from "lucide-react";

export type NavPage =
  | "dashboard"
  | "emails"
  | "tasks"
  | "notes"
  | "meetings"
  | "documents"
  | "followups"
  | "approvals"
  | "integrations"
  | "logs"
  | "settings";

interface SidebarProps {
  activePage: NavPage;
  onSelect: (page: NavPage) => void;
  pendingApprovals: number;
  onLogout: () => void;
}

const NAV_ITEMS: { id: NavPage; label: string; icon: any }[] = [
  { id: "dashboard", label: "Dashboard", icon: LayoutDashboard },
  { id: "emails", label: "Email Assistant", icon: Mail },
  { id: "tasks", label: "Tasks", icon: CheckSquare },
  { id: "notes", label: "Notes", icon: StickyNote },
  { id: "meetings", label: "Meetings", icon: Video },
  { id: "documents", label: "Documents", icon: FileText },
  { id: "followups", label: "Follow-ups", icon: Clock },
  { id: "approvals", label: "Approval Center", icon: ShieldCheck },
  { id: "integrations", label: "Integrations", icon: Plug },
  { id: "logs", label: "Activity Logs", icon: Activity },
  { id: "settings", label: "Settings", icon: Settings },
];

export function Sidebar({ activePage, onSelect, pendingApprovals, onLogout }: SidebarProps) {
  return (
    <aside className="w-64 bg-slate-900 text-slate-100 flex flex-col min-h-screen shrink-0">
      <div className="p-5 border-b border-slate-800 flex items-center gap-3">
        <div className="w-9 h-9 rounded-lg bg-indigo-600 flex items-center justify-center">
          <Bot className="w-5 h-5 text-white" />
        </div>
        <div>
          <h1 className="font-semibold text-sm leading-tight">AI Work Assistant</h1>
          <p className="text-xs text-slate-400">Executive Workspace</p>
        </div>
      </div>

      <nav className="flex-1 p-3 space-y-1 overflow-y-auto">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = activePage === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelect(item.id)}
              className={`w-full flex items-center justify-between px-3 py-2.5 rounded-lg text-sm font-medium transition ${
                active
                  ? "bg-indigo-600 text-white"
                  : "text-slate-300 hover:bg-slate-800 hover:text-white"
              }`}
            >
              <span className="flex items-center gap-3">
                <Icon className="w-4 h-4" />
                {item.label}
              </span>
              {item.id === "approvals" && pendingApprovals > 0 && (
                <span className="px-2 py-0.5 text-xs rounded-full bg-amber-500 text-slate-950 font-semibold">
                  {pendingApprovals}
                </span>
              )}
            </button>
          );
        })}
      </nav>

      <div className="p-3 border-t border-slate-800">
        <button
          onClick={onLogout}
          className="w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm text-slate-300 hover:bg-slate-800 hover:text-white transition"
        >
          <LogOut className="w-4 h-4" />
          Sign Out
        </button>
      </div>
    </aside>
  );
}
