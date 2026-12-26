# Security Controls

## Environment

- Development remains convenient with `.env.example`.
- Production (`DJANGO_ENV=production`) requires `DJANGO_SECRET_KEY`,
  `DJANGO_ALLOWED_HOSTS`, and `DB_PASSWORD`.
- Production refuses `DJANGO_DEBUG=true`.
- HTTPS cookie and redirect behavior is controlled by `DJANGO_HTTPS_COOKIES`,
  `DJANGO_SSL_REDIRECT`, and trusted forwarded/proxy settings.
- Trusted origins must be explicitly configured with
  `DJANGO_CSRF_TRUSTED_ORIGINS`.
- Docker PostgreSQL development credentials are configurable and the published port
  is loopback-bound; production must use managed/protected PostgreSQL and secrets.

## Permissions

Module permissions check authentication and active user, profile and role state.
Superuser access is also denied for inactive users. Module/action permissions are
applied to major business API routers; additional router/object-level review is
still required for every endpoint.

## Posted transactions

Purchase, sale, expense and wage model views/serializers reject ordinary updates
and deletion once posted. Stock movements are immutable and journal entries are
read-only through normal APIs. Corrections should use reversals/returns/adjustments.

## Audit

Audit signals cover selected sensitive models and use instance/database state rather
than the previous process-local before/after dictionary as the sole mechanism.
Password and obvious secret/token fields are excluded. Actor attribution depends on
`AuditActorMiddleware`; database/process-level changes remain outside application
audit coverage.

## Remaining verification

PostgreSQL, HTTPS, proxy/TLS, CORS/cookie behavior, complete router coverage,
object-level authorization and live deployment backup/restore have not been verified.
