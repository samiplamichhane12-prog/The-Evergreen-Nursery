export default function ReportsScreen() {
  const reports = [
    "Purchase reports", "Sales reports", "Product profitability", "Stock valuation", "Dead and damaged stock",
    "Supplier statements", "Customer statements", "Cashbook", "General Ledger", "Trial Balance",
    "Profit and Loss", "Balance Sheet", "Cash Flow",
  ];
  return <div className="space-y-6">
    <div><h1 className="text-2xl font-semibold">Reports</h1><p className="text-sm text-slate-500">Date-filtered operational and accounting reports</p></div>
    <div className="grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
      {reports.map((report) => <a key={report} href="/api/accounting/reports/" className="rounded-lg border bg-white p-4 hover:border-evergreen-700">{report}</a>)}
    </div>
    <div className="flex gap-2 rounded-lg border bg-white p-4">
      <input type="date" className="rounded border px-3 py-2" />
      <input type="date" className="rounded border px-3 py-2" />
      <a href="/api/reports/export/?report=sales&format=csv" className="rounded border px-3 py-2">Export CSV</a>
      <a href="/api/reports/export/?report=sales&format=pdf" className="rounded border px-3 py-2">Export PDF</a>
    </div>
  </div>;
}
