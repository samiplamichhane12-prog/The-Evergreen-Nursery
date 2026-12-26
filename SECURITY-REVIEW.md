# Evergreen Nursery ERP — Technical and Security Audit

Audit date: 2026-12-26  
Scope: repository source and available local validation. Live PostgreSQL, Node/npm,
Docker, browser, HTTPS/domain, and production deployment could not be exercised.

## Security findings

| # | Severity | File | Lines | Vulnerability | Confidence |
|---|----------|------|-------|---------------|------------|
| 1 | 🟠 HIGH | docker-compose.yml | 3-11 | PostgreSQL port is published with hard-coded development credentials. | 10/10 |
| 2 | 🟠 HIGH | backend/config/settings.py | 9-10,65-68 | Predictable fallback secrets/database password and DEBUG default. | 9/10 |
| 3 | 🟡 MEDIUM | backend/apps/accounts/permissions.py; backend/apps/accounts/permissions_by_module.py | 13-28; 6-24 | Deactivated roles/profiles are not checked by module permissions. | 9/10 |
| 4 | 🟠 HIGH | backend/apps/purchases/serializers.py/views.py; backend/apps/sales/serializers.py/views.py | 21-43;18-23;15-40;15-20 | Normal full model updates may allow posted transaction metadata changes. | 9/10 |
| 5 | 🟡 MEDIUM | backend/apps/audit/signals.py | 13-64 | Audit coverage is incomplete and deletion events are absent. | 9/10 |

No critical-severity vulnerability could be confirmed from static source review.

## Hardening applied after the initial review

- Development/production environment handling now distinguishes local defaults from
  production requirements. Production requires a secret, allowed hosts and database
  password and refuses debug mode.
- Docker PostgreSQL port binding is loopback-only and Compose credentials are
  configurable through environment variables.
- Module permissions now check active user, profile and role state.
- Purchase, sale, expense and wage posted records reject normal updates/deletion.
- Audit signals cover additional sensitive models and no longer use a process-local
  dictionary as the sole before/after state mechanism.

These changes do not constitute production certification. PostgreSQL, HTTPS,
deployment cookie/TLS behavior and live role/transaction tests remain unavailable.

## Independent application audit

### Frontend

- Navigation, screens, forms and many actions exist, but there is no available Node/npm
  runtime to build or browser-test them.
- Responsive Tailwind classes are used, although tablet/mobile behavior is not verified.
- Loading, error and empty states are inconsistent across screens.
- Searchable dropdown/reusable product selector source exists, but keyboard and mobile
  behavior is not browser-tested.
- Receipt/PDF links and `window.print()` source exists; actual print layout/PDF output
  is not verified.
- React Router is installed/configured as a provider but several ERP screens are
  represented as active-state tabs rather than tested routes.

### Backend

- Django system checks passed.
- API source exists for the implemented domains, but live endpoint and PostgreSQL
  behavior was unavailable.
- Authentication is session/CSRF-oriented. Cookie flags, HTTPS, CORS/TLS proxy behavior,
  and production origin configuration require deployment verification.
- Permissions exist for several modules, but role/profile activation is not enforced
  and catalogue/accounts URLs have inconsistent permission coverage.
- Validation, immutable stock movements and database transactions are present in parts,
  but concurrent PostgreSQL behavior and every endpoint's validation are not exercised.
- Posted purchase/sale model mutation needs tightening.

### Accounting

- Static source includes balanced posted journal entry creation, reversal, chart,
  reconciliation and report endpoints.
- 21 Django tests pass using an isolated in-memory SQLite test database.
- Trial balance/report correctness and every business integration cannot be certified
  without PostgreSQL and a complete workflow.
- Automatic purchase accounting and several supplier/customer/return accounting
  integrations are not established by the repository evidence reviewed.

### Inventory

- Purchase/sale FIFO, stock-record guards, opening stock and ledger source exist.
- Concurrency uses `select_for_update` in parts, but PostgreSQL row-lock behavior,
  deadlock handling and two-user overselling tests are not executed.
- No complete live purchase-to-warehouse/return/loss reconciliation run passed.

### Security

- Environment/deployment secrets are not production-safe as configured.
- Audit trail exists but is not complete for deletion and all sensitive objects.
- CSRF/CORS/cookie production settings require deployment review.
- No verified backup or restore procedure exists in the repository.

### Deployment

- Docker Compose is development-oriented, not production deployment documentation.
- No verified HTTPS/domain/TLS, Django production settings split, frontend build,
  PostgreSQL production provisioning, backup automation or restore runbook is present.

## Complete business-day workflow

Not executed. The following evidence is unavailable or incomplete:

1. Supplier creation and purchase/partial payment flow.
2. Live plant/pot inventory verification.
3. Dead-plant posting.
4. Sale discounts and partial customer payment.
5. Wage and transportation expense postings.
6. Cashbook/supplier/customer balances.
7. P&L, balance sheet and inventory valuation reconciliation.
8. Report/PDF/CSV generation.

## Validation actually performed

- `python3 manage.py check`: passed.
- Migration consistency check: no changes detected.
- Isolated Django tests: 21 tests passed in SQLite test settings.
- Node/npm, Docker, PostgreSQL and psql: unavailable in the audit environment.

## Unresolved problems and business impact

1. **Production PostgreSQL not verified:** database, migration and lock behavior may fail
   or differ from SQLite. Impact: incorrect/failed financial and stock transactions.
2. **Frontend not built/browser-tested:** user workflows and mobile usability are unknown.
   Impact: unusable controls or unconfirmed responsive behavior.
3. **Complete accounting integrations not certified:** purchases/returns/payments may
   lack required journals. Impact: incorrect P&L, balance sheet or balances.
4. **Concurrent stock tests not executed:** overselling/race behavior unknown.
   Impact: negative or oversold stock and revenue mismatch.
5. **Posted transaction mutation risk:** may allow retrospective falsification.
   Impact: audit and reconciliation failures.
6. **Incomplete audit trail:** deletion and many sensitive objects not audited.
   Impact: weak incident investigation and regulatory/business traceability.
7. **Production security/deployment incomplete:** secrets, TLS, cookies, HTTPS/domain,
   backup/restore and monitoring not verified. Impact: data breach, loss or outage.

## Production-readiness conclusion

**Not production-ready.** Critical workflows and accounting checks have not all actually
passed, and required live runtimes/deployment controls are unavailable.
