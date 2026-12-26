# Test Baseline

Environment: macOS, Python 3.9, repository-local dependencies. PostgreSQL/Docker/psql
and Node/npm were not initially on PATH; a temporary Node 20 download was used to
run frontend build/lint.

## Passed

- `python3 manage.py check` — passed, no issues.
- `python3 manage.py makemigrations --check --dry-run` — no changes detected.
- `DJANGO_SETTINGS_MODULE=config.test_settings python3 manage.py test -v 1` —
  32 tests passed using the isolated in-memory SQLite test settings.
- Focused security tests: inactive user/profile/role access, unauthorized module
  action, unauthorized reversal and posted-record/audit protections passed as part
  of the 29-test suite.
- `npm run build` — passed after temporary Node TypeScript configuration fix.
- PWA production build — passed and generated manifest/service worker.
- Playwright smoke: 1 test passed (login, route render and back navigation).

## Failed

- `npm run lint` — failed. ESLint 9 configuration was missing initially; a flat
  configuration was added, then lint reported existing source violations.
- Frontend lint is therefore **not baseline-clean**.

## Not run / unavailable

- PostgreSQL-backed Django migrations and application server: PostgreSQL/Docker/psql
  unavailable; normal settings connection refused.
- Live API/browser/mobile/PDF/print testing: unavailable.
- PostgreSQL concurrency and locking tests: unavailable.
- Deployment/HTTPS/domain/backup-restore drills: unavailable.
- Existing Playwright setup or browser suite: no working browser runtime/configuration
  was established.

## Commands

```sh
cd backend
python3 manage.py check
python3 manage.py makemigrations --check --dry-run
DJANGO_SETTINGS_MODULE=config.test_settings python3 manage.py test -v 1

cd frontend
npm run build
npm run lint
```
