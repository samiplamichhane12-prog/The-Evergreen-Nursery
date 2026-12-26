# Remaining Work

## Critical

- Provide and verify production PostgreSQL; run migrations and the complete test suite
  against PostgreSQL, not only SQLite test settings.
- Repair and prove posted purchase/sale immutability and reversal/correction workflows.
- Enforce role/profile active state and consistent module/action permissions across
  every API router.
- Complete and test accounting integrations for purchases, supplier payments, customer
  receipts, returns, inventory valuation adjustments and all posted source events.
- Execute and reconcile a complete business-day workflow and concurrent stock tests.
- Replace development credentials/fallback secrets/DEBUG defaults with required
  production environment validation.
- Add/verify HTTPS, secure cookie settings, CORS/proxy policy, secrets management,
  backup automation and restore drills.

## High

- Expand audit logging to deletes and all sensitive transaction/configuration models,
  with reliable before/after serialization and actor attribution.
- Complete report date filters and parity across purchase, sales, profitability,
  valuation, statements, cashbook and accounting reports.
- Verify ReportLab/PDF output and printable receipts in a browser.
- Add live frontend/backend integration and Playwright coverage for navigation, forms,
  dropdowns, errors, loading, mobile/tablet and PDF/print flows.
- Make lint baseline pass or explicitly configure accepted rules; current
  `npm run lint` is not clean.
- Reconcile dashboard figures to posted accounting and inventory records.

## Medium

- Add offline-first capability and synchronization only after core reliability is
  established; none exists in the current repository.
- Remove or justify large frontend bundle/chunk warning and add route/code splitting.
- Add API versioning policy and production error handling review.

## Exact code areas

- Permission enforcement: `backend/apps/accounts/permissions.py`,
  `backend/apps/accounts/permissions_by_module.py`, and all routers/views.
- Posted records: `backend/apps/purchases/views.py`,
  `backend/apps/purchases/serializers.py`, `backend/apps/sales/views.py`,
  `backend/apps/sales/serializers.py`.
- Audit: `backend/apps/audit/signals.py`, `middleware.py`, `models.py`.
- Accounting: `backend/apps/accounting/report_views.py`,
  `backend/apps/accounting/services.py`, and business service modules.
- Inventory concurrency: `backend/apps/inventory/models.py`,
  `backend/apps/inventory/services.py`, `backend/apps/sales/services.py`.
- Frontend lint/type quality: `frontend/src/**`, `frontend/eslint.config.js`.
- Production/deployment: `backend/config/settings.py`, `docker-compose.yml`,
  `infrastructure/`, `docs/SETUP.md`.
