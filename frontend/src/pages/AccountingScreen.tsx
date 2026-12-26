import { useEffect, useState } from "react";
import { api, getCollection } from "../api";

export default function AccountingScreen() {
  const [report, setReport] = useState("trial_balance");
  const [data, setData] = useState<any>([]);

  async function load(next = report) {
    if (next === "general_ledger") setData(await getCollection<any>("/accounting/reports/general-ledger/"));
    else if (next === "trial_balance") setData(await getCollection<any>("/accounting/reports/trial-balance/"));
    else setData((await api.get(`/accounting/reports/?report=${next}`)).data);
  }
  useEffect(() => { load(); }, []);

  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">Accounting</h1><p className="text-sm text-slate-500">Posted-entry reports and controls</p></div>
    <div className="flex flex-wrap gap-2">
      {[
        ["general_ledger", "General Ledger"], ["trial_balance", "Trial Balance"], ["profit_loss", "Profit & Loss"],
        ["balance_sheet", "Balance Sheet"], ["cash_flow", "Cash Flow"], ["receivable", "Accounts Receivable"],
        ["payable", "Accounts Payable"], ["inventory_valuation", "Inventory Valuation"], ["journal", "Journal Register"], ["expense", "Expense Analysis"],
      ].map(([value, label]) => <button key={value} onClick={() => { setReport(value); load(value); }} className={`rounded border px-3 py-2 text-sm ${report === value ? "bg-evergreen-800 text-white" : "bg-white"}`}>{label}</button>)}
    </div>
    <pre className="max-h-[60vh] overflow-auto rounded-lg border bg-white p-4 text-xs">{JSON.stringify(data, null, 2)}</pre>
  </div>;
}
