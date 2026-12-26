# Production Readiness Report

Audit date: 2026-12-26

No production-readiness pass is declared. Real PostgreSQL, HTTPS/domain, live
backup/restore, browser offline operations and deployed synchronization are not
available in the audit environment.

| Acceptance criterion | Status | Evidence | Remaining risk |
|---|---|---|---|
| Fresh PostgreSQL database/migrations | Not tested | No Docker/PostgreSQL/psql runtime available. | Migration, constraint and seed behavior unknown. |
| PostgreSQL concurrent sales/stock/row locking/deadlocks | Not tested | SQLite tests only; no PostgreSQL runtime. | Overselling/race/deadlock risk unknown. |
| Existing-data migration | Not tested | No live database. | Upgrade/data-loss risk unknown. |
| Automated backup/retention | Not tested | `infrastructure/scripts/postgres_backup.sh` exists. | Scheduling, storage encryption and retention not exercised. |
| Restore into separate database | Not tested | `postgres_restore.sh` exists. | Restore correctness unknown until executed. |
| Production Django settings | Partial | Fail-fast environment handling and WhiteNoise/Gunicorn dependencies added. | HTTPS/proxy/domain/runtime verification required. |
| HTTPS/domain/trusted origins | Not tested | Production env example exists. | TLS, proxy headers, CORS/cookies not deployed. |
| Frontend production build/static assets | Passed | Frontend production build passed; PWA assets generated. | Served/hosted HTTPS behavior not tested. |
| Health check/logging/monitoring | Partial | `/healthz/` exists; no monitoring stack verified. | Alerting/log shipping unknown. |
| Migration/deployment/rollback procedure | Partial | Docker Compose and Dockerfiles exist; runbooks incomplete. | No executed deployment/rollback drill. |
| Role login and permissions | Not tested | 29/33 isolated tests include portions. | Live PostgreSQL/browser role matrix unknown. |
| Product/purchase/POS offline acceptance workflow | Not tested | 33 isolated SQLite tests and smoke/PWA build evidence; no complete live flow. | Business-day acceptance not demonstrated. |
| Accounting reconciliation | Partial | SQLite business-day reconciliation test passed. | PostgreSQL/live report and complete integration verification absent. |
| Receipts/PDF/print | Not tested | Source exists. | Browser/Pagination/PDF correctness unknown. |
| Offline sale/purchase/sync/conflict | Not tested | PWA/Dexie/sync source and duplicate upload test exist. | Durable browser/restart/reconnect/conflict flows unknown. |
| Database restore in acceptance | Not tested | No PostgreSQL/pg_restore runtime. | Not acceptable for production acceptance. |

## Actual available evidence

- Django system checks passed.
- Migration consistency reported no changes detected, with PostgreSQL connection
  unavailable.
- 33 isolated Django tests passed under SQLite test settings.
- Frontend PWA production build passed and generated a service worker/manifest.
- Playwright smoke test passed; complete workflow did not.
- Production backup/restore scripts exist but are not executed/verified.

## Critical blockers

1. No real PostgreSQL runtime or PostgreSQL concurrency test.
2. No HTTPS/domain/deployed environment.
3. No executed backup/restore or restore verification.
4. No complete live business-day, offline conflict and duplicate-accounting test.
5. No deployed monitoring/logging/rollback drill.

## Final decision

**Not production-ready.** Do not use live financial data until critical workflow,
accounting, security, PostgreSQL backup/restore, and offline synchronization tests
pass in real deployed environments.
