#!/usr/bin/env sh
set -eu

: "${PGHOST:?PGHOST is required}"
: "${PGPORT:=5432}"
: "${PGDATABASE:?target PGDATABASE is required}"
: "${PGUSER:?PGUSER is required}"
: "${PGPASSWORD:?PGPASSWORD is required}"
: "${BACKUP_FILE:?BACKUP_FILE is required}"

createdb --if-not-exists "$PGDATABASE"
pg_restore --clean --if-exists --no-owner --dbname="$PGDATABASE" "$BACKUP_FILE"
