import { useEffect, useState } from "react";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { api } from "../api";

export default function DashboardScreen() {
  const [data, setData] = useState<any>(null);
  useEffect(() => { api.get("/reports/dashboard/").then((response) => setData(response.data)).catch(() => setData(null)); }, []);
  if (!data) return <div className="text-sm text-slate-500">Loading dashboard…</div>;
  const metrics = [
    ["Today's sales", data.today_sales], ["Today's purchases", data.today_purchases],
    ["Cash inflow", data.today_cash_inflow], ["Cash outflow", data.today_cash_outflow],
    ["Monthly revenue", data.monthly_revenue], ["Monthly expenses", data.monthly_expenses],
    ["Gross profit", data.gross_profit], ["Net profit", data.net_profit],
    ["Inventory valuation", data.inventory_valuation], ["Stock quantity", data.stock_quantity],
    ["Supplier payable", data.supplier_payable], ["Customer receivable", data.customer_receivable],
  ];
  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">Dashboard</h1><p className="text-sm text-slate-500">Live business overview</p></div>
    <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-4">{metrics.map(([label, value]) => <div key={String(label)} className="rounded-lg border bg-white p-4"><div className="text-sm text-slate-500">{label}</div><div className="mt-2 text-xl font-semibold">{String(value)}</div></div>)}</div>
    <section className="h-72 rounded-lg border bg-white p-4">
      <h2 className="font-medium">Monthly sales</h2>
      <ResponsiveContainer width="100%" height="90%">
        <LineChart data={data.charts?.monthly_sales || []}><XAxis dataKey="month" /><YAxis /><Tooltip /><Line type="monotone" dataKey="sales" stroke="#16794b" /></LineChart>
      </ResponsiveContainer>
    </section>
  </div>;
}
