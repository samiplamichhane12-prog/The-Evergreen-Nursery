import { useEffect, useState } from "react";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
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
  X,
} from "lucide-react";
import { api, getCollection } from "./api";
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

type Session = {
  authenticated: boolean;
  id?: number;
  name?: string;
  role?: string | null;
};

type Category = {
  id: number;
  name: string;
  description: string;
  is_active: boolean;
};

const loginSchema = z.object({
  username: z.string().min(1, "Username is required"),
  password: z.string().min(1, "Password is required"),
});

type LoginValues = z.infer<typeof loginSchema>;

const navItems = [
  { label: "Dashboard", icon: BarChart3 },
  { label: "Purchases", icon: ClipboardList },
  { label: "Sales / POS", icon: ShoppingCart },
  { label: "Warehouse", icon: Warehouse },
  { label: "Plant Catalogue", icon: Sprout },
  { label: "Other Products", icon: Package },
  { label: "Stock Loss & Damage", icon: CircleDollarSign },
  { label: "Suppliers", icon: Truck },
  { label: "Customers", icon: Users },
  { label: "Finance", icon: WalletCards },
  { label: "Accounting", icon: WalletCards },
  { label: "Expenses", icon: WalletCards },
  { label: "Wages & Employees", icon: Users },
  { label: "Bills & Reports", icon: ClipboardList },
  { label: "Settings", icon: Menu },
  { label: "User Management", icon: Users },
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
    } catch (error: any) {
      setServerError(error?.response?.data?.detail || "Unable to sign in.");
    }
  }

  return (
    <div className="grid min-h-screen place-items-center bg-slate-50 p-4">
      <form onSubmit={handleSubmit(submit)} className="w-full max-w-sm rounded-lg border bg-white p-6 shadow-sm">
        <h1 className="text-xl font-semibold text-evergreen-900">The Evergreen Nursery</h1>
        <p className="mt-1 text-sm text-slate-500">Sign in to ERP</p>
        <label className="mt-6 block text-sm font-medium">Username</label>
        <input {...register("username")} className="mt-1 w-full rounded border px-3 py-2" autoComplete="username" />
        {errors.username && <p className="mt-1 text-xs text-red-600">{errors.username.message}</p>}
        <label className="mt-4 block text-sm font-medium">Password</label>
        <input type="password" {...register("password")} className="mt-1 w-full rounded border px-3 py-2" autoComplete="current-password" />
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
  const [active, setActive] = useState("Dashboard");
  const [categories, setCategories] = useState<Category[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    getCollection<Category>("/categories/")
      .then(setCategories)
      .catch(() => setError("Unable to reach the backend. Confirm Django is running and PostgreSQL is configured."))
      .finally(() => setLoading(false));
  }, []);

  async function logout() {
    await api.post("/auth/logout/");
    onLogout();
  }

  function navigate(label: string) {
    setActive(label);
    setMobileOpen(false);
  }

  const sidebar = (
    <div className="flex h-full flex-col">
      <div className="flex h-16 items-center justify-between border-b px-4">
        {!collapsed && <span className="font-semibold text-evergreen-900">Evergreen ERP</span>}
        <button className="hidden rounded p-2 text-slate-500 hover:bg-slate-100 md:block" onClick={() => setCollapsed((value) => !value)} aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}>
          {collapsed ? <ChevronRight size={20} /> : <ChevronLeft size={20} />}
        </button>
        <button className="rounded p-2 md:hidden" onClick={() => setMobileOpen(false)} aria-label="Close navigation"><X size={20} /></button>
      </div>
      <nav className="flex-1 space-y-1 overflow-y-auto p-2">
        {navItems.map(({ label, icon: Icon }) => (
          <button key={label} onClick={() => navigate(label)} title={collapsed ? label : undefined} className={`flex w-full items-center gap-3 rounded-md px-3 py-2 text-sm ${active === label ? "bg-evergreen-50 text-evergreen-900" : "text-slate-600 hover:bg-slate-100"}`}>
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
          <div className="font-medium">{active}</div>
          <div className="ml-auto flex items-center gap-3 text-sm">
            <span className="hidden text-slate-500 sm:inline">{session.name}</span>
            <button onClick={logout} className="rounded border px-3 py-1.5 hover:bg-slate-50">Sign out</button>
          </div>
        </header>
        <main className="p-4 md:p-6">
          {error && <div className="mb-4 rounded border border-red-200 bg-red-50 p-3 text-sm text-red-700">{error}</div>}
          {active === "Dashboard" ? <DashboardScreen /> : active === "Plant Catalogue" || active === "Other Products" ? (
            <CatalogueScreen />
          ) : active === "Purchases" ? (
            <PurchasingScreen />
          ) : active === "Warehouse" ? (
            <WarehouseScreen />
          ) : active === "Sales / POS" ? (
            <PosScreen />
          ) : active === "Stock Loss & Damage" ? (
            <LossesReturnsScreen />
          ) : active === "Expenses" || active === "Wages & Employees" ? (
            <ExpensesWorkforceScreen />
          ) : active === "Accounting" ? (
            <AccountingScreen />
          ) : active === "Bills & Reports" ? (
            <ReportsScreen />
          ) : active === "User Management" ? (
            <UserManagementScreen />
          ) : (
            <section className="rounded-lg border bg-white p-6">
              <h1 className="text-xl font-semibold">{active}</h1>
              <p className="mt-2 text-sm text-slate-500">This module is part of the ERP foundation and will be implemented in the next development phase.</p>
            </section>
          )}
        </main>
      </div>
    </div>
  );
}

function Dashboard({ loading, categories }: { loading: boolean; categories: Category[] }) {
  return (
    <div className="space-y-6">
      <div><h1 className="text-2xl font-semibold">Dashboard</h1><p className="text-sm text-slate-500">Business overview</p></div>
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <Metric title="Categories" value={loading ? "…" : String(categories.length)} />
        <Metric title="Products" value="—" />
        <Metric title="Stock value" value="—" />
        <Metric title="Outstanding" value="—" />
      </div>
      <section className="rounded-lg border bg-white p-6">
        <h2 className="font-medium">Database categories</h2>
        {loading ? <p className="mt-3 text-sm text-slate-500">Loading…</p> : categories.length === 0 ? (
          <p className="mt-3 text-sm text-slate-500">No categories have been created.</p>
        ) : (
          <ul className="mt-3 divide-y">{categories.map((category) => <li className="py-2 text-sm" key={category.id}>{category.name}</li>)}</ul>
        )}
      </section>
    </div>
  );
}

function Metric({ title, value }: { title: string; value: string }) {
  return <div className="rounded-lg border bg-white p-5"><div className="text-sm text-slate-500">{title}</div><div className="mt-2 text-2xl font-semibold">{value}</div></div>;
}
