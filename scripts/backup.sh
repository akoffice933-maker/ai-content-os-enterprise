#!/bin/bash
# Backup script for AI Content OS Enterprise

set -euo pipefail

source "$(dirname "$0")/lib/error_handler.sh"

BACKUP_DIR="backups/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$BACKUP_DIR"

log "INFO" "Starting backup to $BACKUP_DIR"

# Backup PostgreSQL
log "INFO" "Backing up PostgreSQL..."
docker compose exec -T postgres pg_dump -U aicontentos aicontentos | gzip > "$BACKUP_DIR/postgres.sql.gz" || {
    log "ERROR" "PostgreSQL backup failed"
    exit 1
}

# Backup workflows
log "INFO" "Backing up workflows..."
if [ -d "workflows" ]; then
    tar -czf "$BACKUP_DIR/workflows.tar.gz" workflows/ || {
        log "WARN" "Workflows backup failed"
    }
fi

# Backup data
log "INFO" "Backing up data..."
if [ -d "data" ]; then
    tar -czf "$BACKUP_DIR/data.tar.gz" data/ || {
        log "WARN" "Data backup failed"
    }
fi

# Backup configuration
log "INFO" "Backing up configuration..."
if [ -d "config" ]; then
    tar -czf "$BACKUP_DIR/config.tar.gz" config/ || {
        log "WARN" "Config backup failed"
    }
fi

# Create backup manifest
cat > "$BACKUP_DIR/manifest.txt" << EOF
Backup created: $(date -Iseconds)
PostgreSQL: $(du -h "$BACKUP_DIR/postgres.sql.gz" | cut -f1)
Workflows: $(du -h "$BACKUP_DIR/workflows.tar.gz" 2>/dev/null | cut -f1 || echo "N/A")
Data: $(du -h "$BACKUP_DIR/data.tar.gz" 2>/dev/null | cut -f1 || echo "N/A")
Config: $(du -h "$BACKUP_DIR/config.tar.gz" 2>/dev/null | cut -f1 || echo "N/A")
EOF

log "INFO" "✅ Backup completed: $BACKUP_DIR"
echo "Backup location: $BACKUP_DIR"
cat "$BACKUP_DIR/manifest.txt"

# Upload to S3/Backblaze if configured
if [ -n "${AWS_S3_BUCKET:-}" ] && [ -n "${AWS_ACCESS_KEY_ID:-}" ] && [ -n "${AWS_SECRET_ACCESS_KEY:-}" ]; then
    log "INFO" "Uploading backup to S3..."
    
    # Install aws-cli if not available
    if ! command -v aws &> /dev/null; then
        log "WARN" "aws-cli not found, installing..."
        pip3 install awscli --quiet || {
            log "WARN" "Failed to install aws-cli, skipping S3 upload"
            exit 0
        }
    fi
    
    S3_PATH="s3://${AWS_S3_BUCKET}/backups/$(basename $BACKUP_DIR)/"
    
    aws s3 sync "$BACKUP_DIR" "$S3_PATH" --quiet && {
        log "INFO" "✅ Backup uploaded to S3: $S3_PATH"
    } || {
        log "WARN" "S3 upload failed, backup saved locally"
    }
fi

# Upload to Backblaze B2 if configured
if [ -n "${B2_BUCKET:-}" ] && [ -n "${B2_APPLICATION_KEY_ID:-}" ] && [ -n "${B2_APPLICATION_KEY:-}" ]; then
    log "INFO" "Uploading backup to Backblaze B2..."
    
    if ! command -v b2 &> /dev/null; then
        log "WARN" "b2-cli not found, installing..."
        pip3 install b2sdk --quiet || {
            log "WARN" "Failed to install b2sdk, skipping B2 upload"
            exit 0
        }
    fi
    
    # Authenticate and upload
    b2 authorize-account "${B2_APPLICATION_KEY_ID}" "${B2_APPLICATION_KEY}" && {
        b2 upload-file "${B2_BUCKET}" "$BACKUP_DIR/postgres.sql.gz" "backups/$(basename $BACKUP_DIR)/postgres.sql.gz" && {
            log "INFO" "✅ Backup uploaded to Backblaze B2"
        } || {
            log "WARN" "B2 upload failed, backup saved locally"
        }
    } || {
        log "WARN" "B2 authentication failed"
    }
fi
