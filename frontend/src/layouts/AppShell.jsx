import { useEffect, useMemo, useState } from "react";
import { NavLink, useLocation, useNavigate } from "react-router-dom";
import {
  Activity,
  BarChart3,
  Boxes,
  ChevronLeft,
  FileText,
  FolderKanban,
  Headphones,
  LayoutDashboard,
  LogOut,
  Package,
  Search,
  Settings,
  Sparkles,
  Users,
  WalletCards,
  X,
} from "lucide-react";
import { me, logout } from "../api/auth";

const links = [
  { label: "Dashboard", to: "/", icon: LayoutDashboard },
  { label: "AI Copilot", to: "/copilot", icon: Sparkles },
  { label: "Products", to: "/products", icon: Package },
  { label: "Price Book", to: "/prices", icon: WalletCards },
  { label: "Inventory", to: "/inventory", icon: Boxes },
  { label: "Customers", to: "/customers", icon: Users },
  { label: "Quotes", to: "/quotes", icon: FileText },
  { label: "Sales Activities", to: "/activities", icon: Activity },
  { label: "Knowledge Center", to: "/knowledge", icon: FolderKanban },
  { label: "Analytics", to: "/analytics", icon: BarChart3 },
  { label: "Employees", to: "/employees", icon: Users },
  { label: "Settings", to: "/settings", icon: Settings },
];

export default function AppShell({ children }) {
  const [collapsed, setCollapsed] = useState(false);
  const [user, setUser] = useState(null);
  const [commandOpen, setCommandOpen] = useState(false);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    me().then(setUser).catch(() => {});
  }, []);

  useEffect(() => {
    const onKey = (event) => {
      if ((event.metaKey || event.ctrlKey) && event.key.toLowerCase() === "k") {
        event.preventDefault();
        setCommandOpen(true);
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const activeLabel = useMemo(
    () => links.find((l) => l.to === location.pathname)?.label || "Zenith AI",
    [location.pathname]
  );

  return (
    <div className="min-h-screen bg-canvas text-slate-900">
      <aside
        className={`fixed inset-y-0 left-0 z-30 hidden border-r border-slate-200 bg-white transition-all lg:flex ${
          collapsed ? "w-20" : "w-64"
        } flex-col`}
      >
        <div className="flex h-16 items-center gap-3 border-b border-slate-100 px-4">
          <div className="grid h-10 w-10 shrink-0 place-items-center rounded-xl bg-slate-950 text-white shadow-soft">
            <Sparkles size={19} />
          </div>
          {!collapsed && (
            <div>
              <div className="font-semibold tracking-tight">Zenith AI</div>
              <div className="text-[11px] text-slate-400">Sales Intelligence</div>
            </div>
          )}
        </div>

        <nav className="flex-1 space-y-1 overflow-y-auto p-3">
          {links.map(({ label, to, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              className={({ isActive }) =>
                `group flex items-center gap-3 rounded-xl px-3 py-2.5 text-sm transition ${
                  isActive
                    ? "bg-slate-950 text-white shadow-soft"
                    : "text-slate-600 hover:bg-slate-100 hover:text-slate-950"
                }`
              }
              title={collapsed ? label : undefined}
            >
              <Icon size={18} className="shrink-0" />
              {!collapsed && <span>{label}</span>}
            </NavLink>
          ))}
        </nav>

        <div className="border-t border-slate-100 p-3">
          <button
            onClick={() => setCollapsed((v) => !v)}
            className="flex w-full items-center justify-center rounded-xl p-2 text-slate-500 hover:bg-slate-100"
          >
            <ChevronLeft size={18} className={collapsed ? "rotate-180" : ""} />
          </button>
        </div>
      </aside>

      <div className={`${collapsed ? "lg:pl-20" : "lg:pl-64"} transition-all`}>
        <header className="sticky top-0 z-20 flex h-16 items-center justify-between border-b border-slate-200/80 bg-white/90 px-4 backdrop-blur md:px-6">
          <div className="flex items-center gap-3">
            <div>
              <div className="text-sm text-slate-400">Workspace</div>
              <div className="font-semibold">{activeLabel}</div>
            </div>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => setCommandOpen(true)}
              className="hidden items-center gap-2 rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm text-slate-500 md:flex"
            >
              <Search size={16} />
              Search
              <span className="ml-4 rounded-md bg-slate-100 px-1.5 py-0.5 text-xs">⌘K</span>
            </button>
            <div className="hidden items-center gap-2 rounded-xl px-2 py-1 sm:flex">
              <div className="grid h-9 w-9 place-items-center rounded-full bg-slate-200 text-sm font-semibold">
                {user?.full_name?.slice(0, 1) || "Z"}
              </div>
              <div className="leading-tight">
                <div className="text-sm font-medium">{user?.full_name || "Zenith User"}</div>
                <div className="text-[11px] text-slate-400">{user?.role || "SALES"}</div>
              </div>
            </div>
            <button
              onClick={() => {
                logout();
                navigate("/login");
              }}
              className="rounded-xl p-2 text-slate-500 hover:bg-slate-100"
              title="Sign out"
            >
              <LogOut size={18} />
            </button>
          </div>
        </header>

        <main className="p-4 md:p-6">{children}</main>
      </div>

      {commandOpen && (
        <div
          className="fixed inset-0 z-50 grid place-items-start bg-slate-950/30 p-4 pt-24 backdrop-blur-sm"
          onClick={() => setCommandOpen(false)}
        >
          <div
            className="w-full max-w-xl rounded-2xl bg-white p-3 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-center gap-2 border-b border-slate-100 px-2 pb-3">
              <Search size={18} className="text-slate-400" />
              <input autoFocus className="w-full outline-none" placeholder="Jump to a workspace..." />
              <button onClick={() => setCommandOpen(false)}>
                <X size={18} className="text-slate-400" />
              </button>
            </div>
            <div className="mt-2 space-y-1">
              {links.slice(0, 8).map((link) => (
                <button
                  key={link.to}
                  onClick={() => {
                    navigate(link.to);
                    setCommandOpen(false);
                  }}
                  className="flex w-full items-center gap-3 rounded-xl px-3 py-3 text-left text-sm hover:bg-slate-50"
                >
                  <link.icon size={17} className="text-slate-500" />
                  {link.label}
                </button>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
