#!/bin/bash

# Database Backup Script for HR Support Ticket System
# This script creates automated backups of the PostgreSQL database

set -e

# Configuration
BACKUP_DIR="/backups"
TIMESTAMP=$(date +"%Y%m%d_%H%M%S")
BACKUP_NAME="hr_tickets_backup_${TIMESTAMP}"
DB_HOST="${DATABASE_HOST:-31.97.217.73}"
DB_PORT="${DATABASE_PORT:-5432}"
DB_NAME="${DATABASE_NAME:-hrtickets}"
DB_USER="${DATABASE_USER:-husain}"
DB_PASSWORD="${DATABASE_PASSWORD:-TT%%oo77}"

# Create backup directory if it doesn't exist
mkdir -p "$BACKUP_DIR"

echo "Starting database backup: $BACKUP_NAME"

# Export password for pg_dump
export PGPASSWORD="$DB_PASSWORD"

# Create backup
pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
        --format=custom \
        --compress=9 \
        --verbose \
        --file="$BACKUP_DIR/$BACKUP_NAME.backup"

# Create SQL dump as well (for easier inspection)
pg_dump -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER" -d "$DB_NAME" \
        --format=plain \
        --no-owner \
        --no-privileges \
        --file="$BACKUP_DIR/$BACKUP_NAME.sql"

# Compress the SQL dump
gzip "$BACKUP_DIR/$BACKUP_NAME.sql"

echo "Backup completed: $BACKUP_DIR/$BACKUP_NAME.backup"
echo "SQL dump: $BACKUP_DIR/$BACKUP_NAME.sql.gz"

# Clean up old backups (keep last 30 days)
find "$BACKUP_DIR" -name "hr_tickets_backup_*.backup" -mtime +30 -delete
find "$BACKUP_DIR" -name "hr_tickets_backup_*.sql.gz" -mtime +30 -delete

echo "Cleanup completed. Old backups removed."

# Unset password
unset PGPASSWORD

echo "Database backup script completed successfully"