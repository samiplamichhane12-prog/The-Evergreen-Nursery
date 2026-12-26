# Implementation Status

Status is based on repository inspection and available automated validation, not on
the assumption that source presence means a feature is complete. PostgreSQL,
Node/npm (initially unavailable; temporary Node 20 was used for build), Docker,
browser automation and a live PostgreSQL service were not available for final
end-to-end certification.

| Capability | Status | Evidence / unresolved behavior |
|---|---|---|
| Authentication and user management | Partially implemented | Session login/logout and custom user APIs exist in `backend/apps/accounts/`; user deactivation and role assignment are source-present, but live PostgreSQL/API/browser tests are absent. Cookie flags, CSRF/CORS and production session security need verification. |
| Role-based permissions | Unsafe or incorrect | Module permission classes exist in `backend/apps/accounts/permissions*.py`, but inactive roles/profiles are not checked and coverage is inconsistent; not all APIs use module permissions. |
| Product catalogue and custom variants | Implemented but not adequately tested | Models/APIs in `backend/apps/catalogue/` and `backend/apps/inventory/`; 21 SQLite tests exist but PostgreSQL and UI/browser behavior are not verified. |
| Suppliers and purchasing | Implemented but not adequately tested | `backend/apps/purchases/`; purchase posting and payments exist. Purchase/supplier accounting integrations and posted-record immutability need verification/fix. |
| Warehouse and stock movements | Implemented but not adequately tested | `backend/apps/inventory/`; opening stock and ledger source exist. Concurrent PostgreSQL behavior and live reconciliation are not tested. |
| FIFO inventory costing | Implemented but not adequately tested | FIFO allocation is in `backend/apps/sales/services.py` and batch fields in `backend/apps/inventory/models.py`. PostgreSQL and overselling/concurrency tests are absent. |
| POS and sales | Implemented but not adequately tested | `frontend/src/pages/PosScreen.tsx`, `backend/apps/sales/`; calculations/accounting source exists. Live browser/API/PDF tests and PostgreSQL concurrency tests are absent. |
| Customer records and payments | Partially implemented | Customer models/API and sale payments exist; complete customer-history/receipt/payment UX and reconciliation need verification. |
| Losses, damaged plants and returns | Implemented but not adequately tested | `backend/apps/inventory/operations.py` and stock-operation APIs; live stock/ledger/accounting/reconciliation tests are incomplete. |
| Expenses and wages | Implemented but not adequately tested | `backend/apps/finance/` and `backend/apps/workforce/`; 21 SQLite tests cover portions. Purchase-expense double-count rules and live accounting need verification. |
| Advanced accounting | Partially implemented | `backend/apps/accounting/`; balanced entry/reversal/report/reconciliation source exists. Several transaction integrations are not established and live report/trial-balance verification is absent. |
| Reports and dashboards | Partially implemented | `backend/apps/reports/`, `frontend/src/pages/DashboardScreen.tsx`, `ReportsScreen.tsx`; real-data source exists, but all requested report/date/export behaviors and reconciliation are not tested. |
| Receipts and PDF exports | Partially implemented | Sale PDF and report export source exist, ReportLab is optional/runtime-dependent, and printable layouts/browser/PDF tests are absent. |
| Audit logs | Unsafe or incorrect | `backend/apps/audit/signals.py` and API exist. Deletions and many sensitive objects are not covered; before/after JSON/error behavior needs verification. |
| Frontend/backend integration | Partially implemented | Axios/Vite proxy source exists, frontend production build passed, but live backend/browser integration and error flows are not verified. |
| Mobile and tablet responsiveness | Not adequately tested | Tailwind responsive classes exist, but no Playwright/browser/device validation ran. |
| Offline-first capability | Missing | No service worker/offline data queue is present. |
| Synchronization | Missing | No offline synchronization/conflict strategy is present. |
| Security and deployment | Unsafe or incorrect | Development Compose credentials are exposed, fallbacks/DEBUG are source-defaults, HTTPS/cookie/CORS/TLS and backup procedures are unverified; see `SECURITY-REVIEW.md`. |
| Database backup and restore | Missing | No tested backup/restore automation or runbook is present. |

## Exact significant gaps

- Posted purchase/sale metadata mutation: inspect `backend/apps/purchases/views.py`,
  `backend/apps/purchases/serializers.py`, `backend/apps/sales/views.py` and
  `backend/apps/sales/serializers.py`.
- Role inactivity: `backend/apps/accounts/permissions.py` and
  `permissions_by_module.py` do not check `Role.is_active` or `UserProfile.is_active`.
- Audit coverage: `backend/apps/audit/signals.py` lacks deletes and many sensitive models.
- Accounting integrations: audit `backend/apps/purchases/services.py`,
  `backend/apps/sales/services.py`, `backend/apps/finance/services.py`,
  `backend/apps/workforce/services.py`, `backend/apps/inventory/operations.py`.
- Report date filters: `backend/apps/accounting/report_views.py`,
  `backend/apps/reports/views.py` and report frontend need complete date/CSV/PDF parity.
- Frontend lint: `frontend/eslint.config.js` now exists, but lint currently reports
  source violations and is not baseline-clean.
