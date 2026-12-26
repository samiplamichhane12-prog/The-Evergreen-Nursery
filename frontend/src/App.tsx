import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Navigate, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import {
  BarChart3,
  ChevronLeft,
  ChevronRight,
  CircleDollarSign,
  ClipboardList,
  Menu,
  Package,
  ShoppingCart,
  Sprout,
  Truck,
  Users,
  Warehouse,
  WalletCards,
  Wifi,
  WifiOff,
  X,
  RefreshCw,
} from "lucide-react";
import { api } from "./api";
import CatalogueScreen from "./pages/CatalogueScreen";
import PurchasingScreen from "./pages/PurchasingScreen";
import WarehouseScreen from "./pages/WarehouseScreen";
import PosScreen from "./pages/PosScreen";
import LossesReturnsScreen from "./pages/LossesReturnsScreen";
import ExpensesWorkforceScreen from "./pages/ExpensesWorkforceScreen";
import AccountingScreen from "./pages/AccountingScreen";
import DashboardScreen from "./pages/DashboardScreen";
import ReportsScreen from "./pages/ReportsScreen";
import UserManagementScreen from "./pages/UserManagementScreen";
import SyncCenterScreen from "./pages/SyncCenterScreen";
import { offlineDB } from "./offline/db";

type Session = {
  authenticated: boolean;
  id?: number;
  name?: string;
  role?: string | null;
};

const loginSchema = z.object({
  username: z.string().min(1, "Username is required"),
  password: z.string().min(1, "Password is required"),
});

type LoginValues = z.infer<typeof loginSchema>;

const navItems = [
  { label: "Dashboard", path: "/", icon: BarChart3 },
  { label: "Purchases", path: "/purchases", icon: ClipboardList },
  { label: "Sales / POS", path: "/sales", icon: ShoppingCart },
  { label: "Warehouse", path: "/warehouse", icon: Warehouse },
  { label: "Plant Catalogue", path: "/catalogue", icon: Sprout },
  { label: "Other Products", path: "/catalogue", icon: Package },
  { label: "Stock Loss & Damage", path: "/losses", icon: CircleDollarSign },
  { label: "Suppliers", path: "/purchases", icon: Truck },
  { label: "Customers", path: "/sales", icon: Users },
  { label: "Finance", path: "/accounting", icon: WalletCards },
  { label: "Accounting", path: "/accounting", icon: WalletCards },
  { label: "Expenses", path: "/expenses", icon: WalletCards },
  { label: "Wages & Employees", path: "/expenses", icon: Users },
  { label: "Bills & Reports", path: "/reports", icon: ClipboardList },
  { label: "Settings", path: "/users", icon: Menu },
  { label: "User Management", path: "/users", icon: Users },
  { label: "Sync Center", path: "/sync", icon: RefreshCw },
];

export default function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [sessionLoading, setSessionLoading] = useState(true);

  useEffect(() => {
    api.get("/auth/session/")
      .then((response) => setSession(response.data))
      .catch(() => setSession({ authenticated: false }))
      .finally(() => setSessionLoading(false));
  }, []);

  if (sessionLoading) {
    return <div className="grid min-h-screen place-items-center text-sm text-slate-500">Loading…</div>;
  }

  if (!session?.authenticated) {
    return <Login onSuccess={setSession} />;
  }

  return <ErpShell session={session} onLogout={() => setSession({ authenticated: false })} />;
}

function Login({ onSuccess }: { onSuccess: (session: Session) => void }) {
  const [serverError, setServerError] = useState("");
  const { register, handleSubmit, formState: { errors, isSubmitting } } = useForm<LoginValues>({
    resolver: zodResolver(loginSchema),
  });

  async function submit(values: LoginValues) {
    setServerError("");
    try {
      const response = await api.post("/auth/login/", values);
      onSuccess(response.data);
    } catch (error: unknown) {
      const response = (error as { response?: { data?: { detail?: string } } }).response;
      setServerError(response?.data?.detail || "Unable to sign in.");
    }
  }

  return (
    <div className="grid min-h-screen place-items-center bg-slate-50 p-4">
      <form onSubmit={handleSubmit(submit)} className="w-full max-w-sm rounded-lg border bg-white p-6 shadow-sm">
        <h1 className="text-xl font-semibold text-evergreen-900">The Evergreen Nursery</h1>
        <p className="mt-1 text-sm text-slate-500">Sign in to ERP</p>
        <label htmlFor="username" className="mt-6 block text-sm font-medium">Username</label>
        <input id="username" {...register("username")} className="mt-1 w-full rounded border px-3 py-2" autoComplete="username" />
        {errors.username && <p className="mt-1 text-xs text-red-600">{errors.username.message}</p>}
        <label htmlFor="password" className="mt-4 block text-sm font-medium">Password</label>
        <input id="password" type="password" {...register("password")} className="mt-1 w-full rounded border px-3 py-2" autoComplete="current-password" />
        {errors.password && <p className="mt-1 text-xs text-red-600">{errors.password.message}</p>}
        {serverError && <p className="mt-4 rounded bg-red-50 p-2 text-sm text-red-700">{serverError}</p>}
        <button disabled={isSubmitting} className="mt-5 w-full rounded bg-evergreen-800 px-4 py-2 text-white disabled:opacity-60">
          {isSubmitting ? "Signing in…" : "Sign in"}
        </button>
      </form>
    </div>
  );
}

function ErpShell({ session, onLogout }: { session: Session; onLogout: () => void }) {
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  const [online, setOnline] = useState(navigator.onLine);
  const navigate = useNavigate();
  const location = useLocation();

  useEffect(() => {
    const update = () => setOnline(navigator.onLine);
    window.addEventListener("online", update);
    window.addEventListener("offline", update);
    return () => {
      window.removeEventListener("online", update);
      window.removeEventListener("offline", update);
    };
  }, []);

  useEffect(() => {
    const beforeUnload = (event: BeforeUnloadEvent) => {
      void offlineDB.transactions.where("status").anyOf(["Pending", "Syncing", "Failed"]).count().then((count) => {
        if (count) event.preventDefault();
      });
    };
    window.addEventListener("beforeunload", beforeUnload);
    return () => window.removeEventListener("beforeunload", beforeUnload);
  }, []);

  async function logout() {
    await api.post("/auth/logout/");
    onLogout();
  }

  const activeItem = navItems.find((item) => item.path === location.pathname) || navItems[0];

  const sidebar = (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between border-b px-4">
        {!collapsed && <span className="font-semibold text-evergreen-900">The Evergreen Nursery</span>}
        <button className="hidden rounded p-2 text-slate-500 hover:bg-slate-100 md:block" onClick={() => setCollapsed((value) => !value)} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
          {collapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
        </button>
        <button className="rounded p-2 md:hidden" onClick={() => setMobileOpen(false)} aria-label="Close navigation"><X size={20} /></button>
      </div>
      <nav className="flex-1 space-y-1 overflow-y-auto p-2" aria-label="Main navigation">
        {navItems.map(({ label, path, icon: Icon }) => (
          <button key={label} onClick={() => { navigate(path); setMobileOpen(false); }} title={collapsed ? label : undefined} className={`flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm ${activeItem.path === path ? "bg-evergreen-50 text-evergreen-900" : "text-slate-600 hover:bg-slate-100"}`}>
            <Icon size={19} className="shrink-0" />
            {!collapsed && <span>{label}</span>}
          </button>
        ))}
      </nav>
    </div>
  );

  return (
    <div className="min-h-screen">
      <aside className={`fixed inset-y-0 left-0 z-40 hidden bg-white shadow-sm md:block ${collapsed ? "w-16" : "w-64"}`}>{sidebar}</aside>
      {mobileOpen && (
        <div className="fixed inset-0 z-50 md:hidden">
          <button className="absolute inset-0 bg-slate-900/40" onClick={() => setMobileOpen(false)} aria-label="Close navigation" />
          <aside className="absolute inset-y-0 left-0 w-72 bg-white shadow-xl">{sidebar}</aside>
        </div>
      )}
      <div className={collapsed ? "md:pl-16" : "md:pl-64"}>
        <header className="sticky top-0 z-30 flex h-16 items-center gap-3 border-b bg-white px-4 md:px-6">
          <button className="rounded p-2 md:hidden" onClick={() => setMobileOpen(true)} aria-label="Open navigation"><Menu /></button>
          <div className="font-medium">{activeItem.label}</div>
          <div className="ml-auto flex items-center gap-3 text-sm">
            <span className="hidden text-slate-500 lg:inline">{new Intl.DateTimeFormat("en-NP", { timeZone: "Asia/Kathmandu", dateStyle: "medium" }).format(new Date())}</span>
            <span className="flex items-center gap-1" title={online ? "Online" : "Offline"}>{online ? <Wifi size={16} /> : <WifiOff size={16} />}{online ? "Online" : "Offline"}</span>
            <span className="hidden text-slate-500 sm:inline">{session.name}</span>
            <button onClick={logout} className="rounded border px-3 py-1.5 hover:bg-slate-50">Sign out</button>
          </div>
        </header>
        <main className="p-4 md:p-6">
          <Routes>
            <Route path="/" element={<DashboardScreen />} />
            <Route path="/purchases" element={<PurchasingScreen />} />
            <Route path="/sales" element={<PosScreen />} />
            <Route path="/warehouse" element={<WarehouseScreen />} />
            <Route path="/catalogue" element={<CatalogueScreen />} />
            <Route path="/losses" element={<LossesReturnsScreen />} />
            <Route path="/expenses" element={<ExpensesWorkforceScreen />} />
            <Route path="/accounting" element={<AccountingScreen />} />
            <Route path="/reports" element={<ReportsScreen />} />
            <Route path="/users" element={<UserManagementScreen />} />
            <Route path="/sync" element={<SyncCenterScreen />} />
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </main>
      </div>
    </div>
  );
}
