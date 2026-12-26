# Synchronization Protocol

The browser posts:

- `uuid`
- `idempotency_key`
- `device_uuid`
- `transaction_type`
- `local_timestamp`
- `payload`

The server authenticates the session, validates or registers the device, and stores
an idempotency record. Sale/purchase synchronization is implemented in
`backend/apps/sync/views.py`; unsupported types are recorded as conflicts rather
than silently discarded.

The central server allocates official sale/purchase references. Offline references
must remain labeled provisional.

Sync responses:

- `synced` with `server_reference`
- `conflict` with detail
- validation/server failures are retried or left failed

This implementation does not claim full offline business coverage, Background Sync
replacement, or PostgreSQL concurrency certification.
