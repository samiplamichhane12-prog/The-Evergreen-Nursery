import Dexie, { type Table } from "dexie";

export type PendingTransaction = {
  uuid: string;
  idempotencyKey: string;
  deviceUuid: string;
  userId: string;
  type: string;
  localTimestamp: string;
  payload: unknown;
  status: "Pending" | "Syncing" | "Synced" | "Conflict" | "Failed";
  retryCount: number;
  lastError?: string;
  serverReference?: string;
};

export type SyncMetadata = { key: string; value: string };

class EvergreenOfflineDB extends Dexie {
  products!: Table<{ id: number; [key: string]: unknown }, number>;
  variants!: Table<{ id: number; [key: string]: unknown }, number>;
  categories!: Table<{ id: number; [key: string]: unknown }, number>;
  attributes!: Table<{ id: number; [key: string]: unknown }, number>;
  stock!: Table<{ variantId: number; quantity: string | number }, number>;
  customers!: Table<{ id: number; [key: string]: unknown }, number>;
  suppliers!: Table<{ id: number; [key: string]: unknown }, number>;
  transactions!: Table<PendingTransaction, string>;
  syncMetadata!: Table<SyncMetadata, string>;
  syncHistory!: Table<{ id?: number; timestamp: string; status: string; detail: string }, number>;
  conflicts!: Table<{ id?: number; transactionUuid: string; detail: string; status: string }, number>;

  constructor() {
    super("EvergreenERP");
    this.version(1).stores({
      products: "id",
      variants: "id",
      categories: "id",
      attributes: "id",
      stock: "variantId",
      customers: "id",
      suppliers: "id",
      transactions: "uuid,idempotencyKey,status",
      syncMetadata: "key",
      syncHistory: "++id,timestamp,status",
      conflicts: "++id,transactionUuid,status",
    });
  }
}

export const offlineDB = new EvergreenOfflineDB();
