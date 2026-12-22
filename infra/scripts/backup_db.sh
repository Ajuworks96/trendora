#!/usr/bin/env bash
set -euo pipefail

# Compressed PostgreSQL backup with retention pruning (default 7 days).
# Usage: ./infra/scripts/backup_db.sh [/var/backups/trendora]

BACKUP_DIR="${1:-/var/backups/trendora}"
RETENTION_DAYS="${BACKUP_RETENTION_DAYS:-7}"
COMPOSE_FILE="${COMPOSE_FILE:-infra/docker/docker-compose.yml}"
ENV_FILE="${ENV_FILE:-.env}"
TIMESTAMP="$(date -u +%Y%m%dT%H%M%SZ)"

mkdir -p "${BACKUP_DIR}"
OUT_FILE="${BACKUP_DIR}/trendora_pg_${TIMESTAMP}.sql.gz"

echo "Backing up PostgreSQL from ${COMPOSE_FILE} to ${OUT_FILE}..."
docker compose --env-file "${ENV_FILE}" -f "${COMPOSE_FILE}" exec -T db pg_dump -U trendora -d trendora --no-owner --no-acl | gzip -9 > "${OUT_FILE}"

echo "Pruning backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "trendora_pg_*.sql.gz" -type f -mtime +"${RETENTION_DAYS}" -delete

ls -lh "${OUT_FILE}"
echo "Backup completed cleanly."
