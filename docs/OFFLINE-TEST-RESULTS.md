# Offline Test Results

## Automated

- 33 Django tests passed in the isolated SQLite test settings, including a sync API
  duplicate-upload test.
- PWA and frontend production build passed and generated `dist/sw.js`,
  `manifest.webmanifest`, and precached application-shell assets.

## Not demonstrated

- IndexedDB persistence across browser closure/restart.
- Offline sale persistence and refresh reopening.
- Interrupted synchronization recovery.
- Server outage/backoff behavior.
- Partial batch failure/dependency ordering.
- Two-device PostgreSQL stock conflict.
- Duplicate journal prevention in live synchronization sale/purchase flows.
- Permission failures and every offline operation type.

These scenarios remain unverified. The system should not be described as complete
offline-first ERP synchronization until browser/SQLite/PostgreSQL tests demonstrate
durable queueing, safe retries, idempotency and conflict handling.
