#!/bin/bash
set -e

# Database backup script
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_DIR="backups"
BACKUP_FILE="$BACKUP_DIR/db_backup_$TIMESTAMP.sql"

mkdir -p $BACKUP_DIR

echo "Creating database backup..."
pg_dump $DATABASE_URL > $BACKUP_FILE

echo "Backup created: $BACKUP_FILE"

# Keep only last 7 backups
ls -t $BACKUP_DIR/db_backup_*.sql | tail -n +8 | xargs rm -f

echo "Backup completed successfully!"