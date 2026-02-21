#!/bin/bash
# Full system test script

set -euo pipefail

source "$(dirname "$0")/lib/error_handler.sh"

log "INFO" "Running full system tests..."

# Test 1: Docker services
log "INFO" "Test 1: Checking Docker services..."
docker compose ps | grep -q "Up" || {
    log "ERROR" "Docker services are not running"
    exit 1
}

# Test 2: PostgreSQL connection
log "INFO" "Test 2: Testing PostgreSQL connection..."
docker compose exec -T postgres pg_isready -U aicontentos || {
    log "ERROR" "PostgreSQL connection failed"
    exit 1
}

# Test 3: Redis connection
log "INFO" "Test 3: Testing Redis connection..."
docker compose exec -T redis redis-cli ping | grep -q "PONG" || {
    log "ERROR" "Redis connection failed"
    exit 1
}

# Test 4: n8n health
log "INFO" "Test 4: Testing n8n health..."
curl -f -s http://localhost:5678/healthz > /dev/null || {
    log "ERROR" "n8n health check failed"
    exit 1
}

# Test 5: Database migrations
log "INFO" "Test 5: Checking database schema..."
docker compose exec -T postgres psql -U aicontentos -d aicontentos -c "\dt" | grep -q "pending_news" || {
    log "ERROR" "Database schema not initialized"
    exit 1
}

log "INFO" "✅ All tests passed!"
