#!/usr/bin/env bash
# Perfumes EYE - PostgreSQL Restore Script
# Restores database from a backup file

set -euo pipefail

# Configuration
CONTAINER_NAME="${CONTAINER_NAME:-perfumes-eye-db}"
DB_NAME="${POSTGRES_DB:-perfumes_eye}"
DB_USER="${POSTGRES_USER:-perfumes_eye}"
BACKUP_DIR="${BACKUP_DIR:-/backups}"

# Usage
usage() {
    echo "Usage: $0 <backup_file>"
    echo "  backup_file: Path to backup file (relative to BACKUP_DIR or absolute)"
    echo "  Example: $0 perfumes_eye_perfumes_eye_20241201_030000.sql.gz"
    echo ""
    echo "Available backups:"
    ls -lh "${BACKUP_DIR}"/perfumes_eye_${DB_NAME}_*.sql.gz 2>/dev/null || echo "  (none found)"
    exit 1
}

# Check arguments
if [[ $# -ne 1 ]]; then
    usage
fi

BACKUP_FILE="${1}"

# If not absolute path, prepend BACKUP_DIR
if [[ "${BACKUP_FILE}" != /* ]]; then
    BACKUP_FILE="${BACKUP_DIR}/${BACKUP_FILE}"
fi

# Verify backup file exists
if [[ ! -f "${BACKUP_FILE}" ]]; then
    echo "ERROR: Backup file not found: ${BACKUP_FILE}" >&2
    usage
fi

echo "[$(date)] Starting restore of ${DB_NAME} from ${BACKUP_FILE}..."
echo "WARNING: This will DESTROY all current data in ${DB_NAME}!"
read -p "Are you sure you want to continue? (yes/no): " -r
if [[ ! ${REPLY} =~ ^[Yy][Ee][Ss]$ ]]; then
    echo "Aborted."
    exit 1
fi

# Stop application containers to prevent connections during restore
echo "[$(date)] Stopping application services..."
docker compose -f docker-compose.prod.yml stop backend frontend caddy 2>/dev/null || true

# Drop and recreate database
echo "[$(date)] Dropping and recreating database..."
docker exec -e PGPASSWORD="${POSTGRES_PASSWORD}" "${CONTAINER_NAME}" \
    psql -U "${DB_USER}" -d postgres -c "DROP DATABASE IF EXISTS \"${DB_NAME}\"; CREATE DATABASE \"${DB_NAME}\" OWNER \"${DB_USER}\";"

# Restore from backup
echo "[$(date)] Restoring from backup..."
if [[ "${BACKUP_FILE}" == *.gz ]]; then
    gunzip -c "${BACKUP_FILE}" | docker exec -i -e PGPASSWORD="${POSTGRES_PASSWORD}" "${CONTAINER_NAME}" \
        psql -U "${DB_USER}" -d "${DB_NAME}"
else
    docker exec -i -e PGPASSWORD="${POSTGRES_PASSWORD}" "${CONTAINER_NAME}" \
        psql -U "${DB_USER}" -d "${DB_NAME}" < "${BACKUP_FILE}"
fi

if [[ ${PIPESTATUS[0]} -ne 0 ]]; then
    echo "[$(date)] ERROR: Restore failed" >&2
    exit 1
fi

echo "[$(date)] Restore completed successfully"
echo "[$(date)] Restarting application services..."
docker compose -f docker-compose.prod.yml start backend frontend caddy

echo "[$(date)] Waiting for services to be healthy..."
sleep 10

# Verify restore
if docker compose -f docker-compose.prod.yml exec -T backend curl -f http://localhost:8000/health/ready >/dev/null 2>&1; then
    echo "[$(date)] Health check passed - restore verified"
else
    echo "[$(date)] WARNING: Health check failed - please verify manually"
fi

echo "[$(date)] Restore process completed"