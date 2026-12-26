import { useEffect, useState } from "react";
import { liveQuery } from "dexie";
import { offlineDB, type PendingTransaction } from "../offline/db";
import { synchronize } from "../offline/sync";

export default function SyncCenterScreen() {
  const [transactions, setTransactions] = useState<PendingTransaction[]>([]);
  const [lastSync, setLastSync] = useState<string | null>(null);
  const [conflicts, setConflicts] = useState<any[]>([]);

  useEffect(() => {
    const subscription = liveQuery(() => offlineDB.transactions.toArray()).subscribe({
      next: setTransactions,
      error: () => setTransactions([]),
    });
    offlineDB.syncMetadata.get("lastSuccessfulSync").then((row) => setLastSync(row?.value || null));
    offlineDB.conflicts.toArray().then(setConflicts);
    return () => subscription.unsubscribe();
  }, []);

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between gap-3">
        <div><h1 className="text-2xl font-semibold">Sync Center</h1><p className="text-sm text-slate-500">Local provisional transactions</p></div>
        <button onClick={() => void synchronize()} className="rounded bg-evergreen-800 px-4 py-2 text-white">Sync now</button>
      </div>
      <p className="text-sm">Last successful synchronization: {lastSync || "Never"}</p>
      <div className="overflow-x-auto rounded-lg border bg-white">
        <table className="w-full text-sm"><thead><tr className="text-left"><th className="p-3">Type</th><th>Local reference</th><th>Status</th><th>Retries</th><th>Error</th></tr></thead><tbody>
          {transactions.map((transaction) => <tr key={transaction.uuid} className="border-t"><td className="p-3">{transaction.type}</td><td>{transaction.uuid}</td><td>{transaction.status}</td><td>{transaction.retryCount}</td><td>{transaction.lastError || "—"}</td></tr>)}
        </tbody></table>
      </div>
      {transactions.length === 0 && <p className="text-sm text-slate-500">No queued transactions.</p>}
      <section className="rounded-lg border bg-white p-4">
        <h2 className="font-medium">Conflicts</h2>
        {conflicts.length ? conflicts.map((conflict) => <div key={conflict.id} className="mt-2 text-sm">{conflict.transactionUuid}: {conflict.detail}</div>) : <p className="mt-2 text-sm text-slate-500">No conflicts.</p>}
      </section>
    </div>
  );
}
