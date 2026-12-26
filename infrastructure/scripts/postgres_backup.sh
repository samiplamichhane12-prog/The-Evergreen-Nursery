#!/usr/bin/env sh
set -eu

: "${PGHOST:?PGHOST is required}"
: "${PGPORT:=5432}"
: "${PGDATABASE:?PGDATABASE is required}"
: "${PGUSER:?PGUSER is required}"
: "${BACKUP_DIR:?BACKUP_DIR is required}"
: "${PGPASSWORD:?PGPASSWORD is required}"

mkdir -p "$BACKUP_DIR"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
file="$BACKUP_DIR/${PGDATABASE}-${stamp}.dump"
pg_dump --format=custom --no-owner --file="$file" "$PGDATABASE"
chmod 600 "$file"
find "$BACKUP_DIR" -type f -name "${PGDATABASE}-*.dump" -mtime +"${RETENTION_DAYS:-30}" -delete
printf '%s\n' "$file"
