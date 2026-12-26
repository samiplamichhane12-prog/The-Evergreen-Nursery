import { api } from "../api";
import { offlineDB } from "./db";

let syncing = false;

export async function synchronize() {
  if (syncing || !navigator.onLine) return;
  syncing = true;
  try {
    await api.get("/auth/session/");
  } catch {
    await offlineDB.syncHistory.add({ timestamp: new Date().toISOString(), status: "Failed", detail: "Server unreachable" });
    syncing = false;
    return;
  }

  const pending = await offlineDB.transactions.where("status").anyOf(["Pending", "Failed"]).sortBy("localTimestamp");
  for (const transaction of pending) {
    await offlineDB.transactions.update(transaction.uuid, { status: "Syncing" });
    try {
      const response = await api.post("/sync/transactions/", {
        uuid: transaction.uuid,
        idempotency_key: transaction.idempotencyKey,
        device_uuid: transaction.deviceUuid,
        user_id: transaction.userId,
        transaction_type: transaction.type,
        local_timestamp: transaction.localTimestamp,
        payload: transaction.payload,
      });
      if (response.data.status === "conflict") {
        await offlineDB.transactions.update(transaction.uuid, { status: "Conflict", lastError: response.data.detail });
        await offlineDB.conflicts.add({ transactionUuid: transaction.uuid, detail: response.data.detail, status: "Open" });
      } else {
        await offlineDB.transactions.update(transaction.uuid, { status: "Synced", serverReference: response.data.server_reference });
      }
    } catch (error: unknown) {
      const detail = error instanceof Error ? error.message : "Synchronization failed";
      await offlineDB.transactions.update(transaction.uuid, {
        status: "Failed",
        retryCount: (transaction.retryCount || 0) + 1,
        lastError: detail,
      });
    }
  }
  await offlineDB.syncMetadata.put({ key: "lastSuccessfulSync", value: new Date().toISOString() });
  await offlineDB.syncHistory.add({ timestamp: new Date().toISOString(), status: "Completed", detail: `${pending.length} transaction(s) processed` });
  syncing = false;
}

export function startSynchronization() {
  void synchronize();
  window.addEventListener("online", () => void synchronize());
}
