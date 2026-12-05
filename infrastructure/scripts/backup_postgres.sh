#!/usr/bin/env bash
# Perfumes EYE - PostgreSQL Backup Script
# Creates timestamped backups with retention policy

set -euo pipefail

# Configuration
CONTAINER_NAME="${CONTAINER_NAME:-perfumes-eye-db}"
DB_NAME="${POSTGRES_DB:-perfumes_eye}"
DB_USER="${POSTGRES_USER:-perfumes_eye}"
BACKUP_DIR="${BACKUP_DIR:-/backups}"
RETENTION_DAYS="${RETENTION_DAYS:-30}"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_FILE="${BACKUP_DIR}/perfumes_eye_${DB_NAME}_${TIMESTAMP}.sql.gz"

# Ensure backup directory exists
mkdir -p "${BACKUP_DIR}"

echo "[$(date)] Starting backup of ${DB_NAME}..."

# Create backup using pg_dump from inside the container
docker exec -e PGPASSWORD="${POSTGRES_PASSWORD}" "${CONTAINER_NAME}" \
    pg_dump -U "${DB_USER}" -d "${DB_NAME}" \
    --no-owner --no-privileges --no-tablespaces \
    --clean --if-exists --create \
    | gzip > "${BACKUP_FILE}"

if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    echo "[$(date)] ERROR: pg_dump failed" >&2
    rm -f "${BACKUP_FILE}"
    exit 1
fi

# Verify backup file exists and is not empty
if [[ ! -s "${BACKUP_FILE}" ]]; then
    echo "[$(date)] ERROR: Backup file is empty" >&2
    rm -f "${BACKUP_FILE}"
    exit 1
fi

BACKUP_SIZE=$(du -h "${BACKUP_FILE}" | cut -f1)
echo "[$(date)] Backup completed: ${BACKUP_FILE} (${BACKUP_SIZE})"

# Cleanup old backups
echo "[$(date)] Cleaning up backups older than ${RETENTION_DAYS} days..."
find "${BACKUP_DIR}" -name "perfumes_eye_${DB_NAME}_*.sql.gz" -type f -mtime +${RETENTION_DAYS} -delete

# List remaining backups
echo "[$(date)] Remaining backups:"
ls -lh "${BACKUP_DIR}"/perfumes_eye_${DB_NAME}_*.sql.gz 2>/dev/null || echo "  (none)"

echo "[$(date)] Backup process completed successfully"