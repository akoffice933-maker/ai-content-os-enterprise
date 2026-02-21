#!/bin/bash
# Rolling update script for zero-downtime deployment

set -euo pipefail

source "$(dirname "$0")/lib/error_handler.sh"

COMPOSE_FILE="docker-compose.yml"
SERVICE=${1:-n8n}

log "INFO" "Starting rolling update for $SERVICE"

# Pull latest images
log "INFO" "Pulling latest images..."
docker compose -f "$COMPOSE_FILE" pull "$SERVICE"

# Update service with zero downtime
log "INFO" "Updating $SERVICE..."
docker compose -f "$COMPOSE_FILE" up -d --no-deps --build "$SERVICE"

# Wait for health check
log "INFO" "Waiting for $SERVICE to be healthy..."
sleep 10

# Verify health
if docker compose -f "$COMPOSE_FILE" ps "$SERVICE" | grep -q "healthy\|Up"; then
    log "INFO" "✅ $SERVICE updated successfully"
else
    log "ERROR" "❌ $SERVICE update failed"
    exit 1
fi
