#!/bin/bash

# Database Restore Script for HR Support Ticket System
# This script restores the PostgreSQL database from a backup

set -e

# Configuration
BACKUP_DIR="/backups"
DB_HOST="${DATABASE_HOST:-31.97.217.73}"
DB_PORT="${DATABASE_PORT:-5432}"
DB_NAME="${DATABASE_NAME:-hrtickets}"
DB_USER="${DATABASE_USER:-husain}"
DB_PASSWORD="${DATABASE_PASSWORD:-TT%%oo77}"

# Check if backup file is provided
if [ $# -eq 0 ]; then
    echo "Usage: $0 <backup_file>"
    echo "Available backups:"
    ls -la "$BACKUP_DIR"/hr_tickets_backup_*.backup
    exit 1
fi

BACKUP_FILE="$1"

# Check if backup file exists
if [ ! -f "$BACKUP_FILE" ]; then
    echo "Backup file not found: $BACKUP_FILE"
    exit 1
fi

echo "Starting database restore from: $BACKUP_FILE"
echo "WARNING: This will overwrite the current database!"
read -p "Are you sure you want to continue? (yes/no): " -r
if [[ ! $REPLY =~ ^yes$ ]]; then
    echo "Restore cancelled."
    exit 1
fi

# Export password for pg_restore
export PGPASSWORD="$DB_PASSWORD"

# Terminate active connections to the database
echo "Terminating active connections..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -c "
SELECT pg_terminate_backend(pid)
FROM pg_stat_activity
WHERE datname = '$DB_NAME' AND pid <> pg_backend_pid();"

# Drop and recreate database
echo "Dropping and recreating database..."
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -c "DROP DATABASE IF EXISTS $DB_NAME;"
psql -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d postgres -c "CREATE DATABASE $DB_NAME;"

# Restore from backup
echo "Restoring database..."
pg_restore -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
           --verbose \
           --clean \
           --if-exists \
           --create \
           "$BACKUP_FILE"

echo "Database restore completed successfully"

# Unset password
unset PGPASSWORD