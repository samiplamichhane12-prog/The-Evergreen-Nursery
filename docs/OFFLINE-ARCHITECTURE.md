# Offline Architecture

The central PostgreSQL database remains authoritative. The browser uses Dexie/IndexedDB
as a local working store and durable outbound queue. IndexedDB must not contain
passwords, session secrets or authentication tokens.

## PWA

`vite-plugin-pwa` generates a manifest and service worker. Application shell assets
are precached; API requests use `NetworkOnly` and are not indiscriminately cached.
The offline fallback is `public/offline.html`.

## Local database

`frontend/src/offline/db.ts` defines versioned tables for products, variants,
categories, attributes, stock snapshots, customers, suppliers, queued transactions,
sync metadata/history/conflicts and device metadata (device UUID in localStorage).

## Durable queue

`frontend/src/offline/queue.ts` creates UUID and idempotency-key transactions and
persists them in IndexedDB before success is shown. The sync service retries
pending/failed records and records progress/conflicts.

## Limitations

Offline transaction creation is not yet wired from every business screen. Cached
catalogue/stock refresh and logout retention policies require operational review.
Browser closure/restart and real interrupted synchronization require Playwright
and IndexedDB-backed end-to-end tests.
