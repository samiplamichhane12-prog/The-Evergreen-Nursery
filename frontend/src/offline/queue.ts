import { offlineDB, type PendingTransaction } from "./db";

export function uuid() {
  return crypto.randomUUID();
}

export function getDeviceUuid() {
  let deviceUuid = localStorage.getItem("evergreen-device-uuid");
  if (!deviceUuid) {
    deviceUuid = uuid();
    localStorage.setItem("evergreen-device-uuid", deviceUuid);
  }
  return deviceUuid;
}

export async function queueTransaction(input: {
  type: string;
  userId: string;
  payload: unknown;
}) {
  const transactionUuid = uuid();
  const transaction: PendingTransaction = {
    uuid: transactionUuid,
    idempotencyKey: uuid(),
    deviceUuid: getDeviceUuid(),
    userId: input.userId,
    type: input.type,
    localTimestamp: new Date().toISOString(),
    payload: input.payload,
    status: "Pending",
    retryCount: 0,
  };
  await offlineDB.transactions.put(transaction);
  return transaction;
}
