#!/bin/bash
# AI Content OS Enterprise - Main Entrypoint Script
# Handles initialization, startup, health checks, and shutdown

set -euo pipefail

# Load error handler
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/lib/error_handler.sh"

# Configuration
COMPOSE_FILE="docker-compose.yml"
COMPOSE_GRAFANA="docker-compose.grafana.yml"
COMPOSE_LOGGING="docker-compose.logging.yml"
PROJECT_NAME="aicontentos"

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Print banner
print_banner() {
    echo -e "${BLUE}"
    echo "╔══════════════════════════════════════════════════════════╗"
    echo "║     AI Content OS Enterprise v1.0 - Entrypoint         ║"
    echo "╚══════════════════════════════════════════════════════════╝"
    echo -e "${NC}"
}

# Initialize system
init() {
    log "INFO" "Initializing AI Content OS Enterprise..."
    
    # Check if .env exists
    if [ ! -f .env ]; then
        log "WARN" ".env file not found. Creating from .env.example..."
        if [ -f .env.example ]; then
            cp .env.example .env
            log "WARN" "Please edit .env file with your configuration!"
            exit 1
        else
            log "ERROR" ".env.example not found!"
            exit 1
        fi
    fi
    
    # Create necessary directories
    mkdir -p backups/postgres backups/workflows logs/n8n logs/nginx data
    
    # Set permissions
    chmod +x scripts/*.sh 2>/dev/null || true
    
    # Check Docker
    if ! command -v docker &> /dev/null; then
        log "ERROR" "Docker is not installed!"
        exit 1
    fi
    
    if ! command -v docker compose &> /dev/null && ! command -v docker-compose &> /dev/null; then
        log "ERROR" "Docker Compose is not installed!"
        exit 1
    fi
    
    # Generate secrets if not already set (critical for security)
    if [ -f .env ]; then
        if grep -q "JWT_SECRET=ChangeThisSecret" .env || \
           grep -q "ADMIN_PASSWORD=admin123" .env || \
           grep -q "DB_PASSWORD=ChangeThisPassword" .env; then
            log "WARN" "Default secrets detected! Generating new secrets..."
            if [ -f scripts/generate-secrets.sh ]; then
                chmod +x scripts/generate-secrets.sh
                scripts/generate-secrets.sh .env
                log "INFO" "✅ Secrets regenerated. Please review .env file."
            fi
        fi
    fi
    
    log "INFO" "✅ Initialization complete"
}

# Start services
start() {
    log "INFO" "Starting AI Content OS Enterprise..."
    print_banner
    
    # Start main stack
    log "INFO" "Starting main services (PostgreSQL, Redis, n8n, Nginx)..."
    docker compose -f "$COMPOSE_FILE" up -d
    
    # Wait for services to be healthy
    log "INFO" "Waiting for services to be ready..."
    sleep 10
    
    # Health checks
    health_check "PostgreSQL" "http://localhost:5432" 10 5 || true
    health_check "n8n" "http://localhost:5678/healthz" 30 5 || true
    
    # Initialize SSL if domain is set
    if [ -n "${DOMAIN:-}" ] && [ "$DOMAIN" != "localhost" ] && [ -f scripts/init-ssl.sh ]; then
        log "INFO" "Initializing SSL certificates..."
        chmod +x scripts/init-ssl.sh
        scripts/init-ssl.sh || log "WARN" "SSL initialization failed, continuing without SSL"
    fi
    
    # Start monitoring (optional)
    if [ "${ENABLE_MONITORING:-false}" = "true" ]; then
        log "INFO" "Starting monitoring stack..."
        docker compose -f "$COMPOSE_GRAFANA" up -d
    fi
    
    # Start logging (optional)
    if [ "${ENABLE_LOGGING:-false}" = "true" ]; then
        log "INFO" "Starting logging stack..."
        docker compose -f "$COMPOSE_LOGGING" up -d
    fi
    
    log "INFO" "✅ All services started"
    echo -e "${GREEN}"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  🚀 AI Content OS Enterprise is running!"
    echo ""
    echo "  📊 n8n:        http://localhost:5678"
    echo "  📈 Grafana:    http://localhost:3000 (if enabled)"
    echo "  📉 Prometheus: http://localhost:9090 (if enabled)"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo -e "${NC}"
}

# Stop services
stop() {
    log "INFO" "Stopping AI Content OS Enterprise..."
    
    docker compose -f "$COMPOSE_FILE" down
    docker compose -f "$COMPOSE_GRAFANA" down 2>/dev/null || true
    docker compose -f "$COMPOSE_LOGGING" down 2>/dev/null || true
    
    log "INFO" "✅ All services stopped"
}

# Restart services
restart() {
    log "INFO" "Restarting AI Content OS Enterprise..."
    stop
    sleep 5
    start
}

# Health check
health() {
    log "INFO" "Checking system health..."
    
    local all_healthy=true
    
    # Check PostgreSQL
    if docker compose -f "$COMPOSE_FILE" exec -T postgres pg_isready -U aicontentos &>/dev/null; then
        echo -e "${GREEN}✅ PostgreSQL: Healthy${NC}"
    else
        echo -e "${RED}❌ PostgreSQL: Unhealthy${NC}"
        all_healthy=false
    fi
    
    # Check Redis
    if docker compose -f "$COMPOSE_FILE" exec -T redis redis-cli ping &>/dev/null; then
        echo -e "${GREEN}✅ Redis: Healthy${NC}"
    else
        echo -e "${RED}❌ Redis: Unhealthy${NC}"
        all_healthy=false
    fi
    
    # Check n8n
    if curl -f -s http://localhost:5678/healthz &>/dev/null; then
        echo -e "${GREEN}✅ n8n: Healthy${NC}"
    else
        echo -e "${RED}❌ n8n: Unhealthy${NC}"
        all_healthy=false
    fi
    
    # Check Nginx
    if curl -f -s http://localhost/healthz &>/dev/null; then
        echo -e "${GREEN}✅ Nginx: Healthy${NC}"
    else
        echo -e "${YELLOW}⚠️  Nginx: Not accessible${NC}"
    fi
    
    if [ "$all_healthy" = true ]; then
        echo -e "${GREEN}✅ All critical services are healthy${NC}"
        return 0
    else
        echo -e "${RED}❌ Some services are unhealthy${NC}"
        return 1
    fi
}

# Show logs
logs() {
    local service=${1:-}
    
    if [ -z "$service" ]; then
        docker compose -f "$COMPOSE_FILE" logs -f
    else
        docker compose -f "$COMPOSE_FILE" logs -f "$service"
    fi
}

# Show status
status() {
    echo -e "${BLUE}Service Status:${NC}"
    docker compose -f "$COMPOSE_FILE" ps
    
    if [ "${ENABLE_MONITORING:-false}" = "true" ]; then
        echo ""
        echo -e "${BLUE}Monitoring Stack:${NC}"
        docker compose -f "$COMPOSE_GRAFANA" ps
    fi
}

# Backup
backup() {
    log "INFO" "Creating backup..."
    
    local backup_dir="backups/$(date +%Y%m%d_%H%M%S)"
    mkdir -p "$backup_dir"
    
    # Backup PostgreSQL
    log "INFO" "Backing up PostgreSQL..."
    docker compose -f "$COMPOSE_FILE" exec -T postgres pg_dump -U aicontentos aicontentos > "$backup_dir/postgres.sql" || true
    
    # Backup workflows
    log "INFO" "Backing up workflows..."
    cp -r workflows "$backup_dir/" 2>/dev/null || true
    
    # Backup data
    log "INFO" "Backing up data..."
    tar -czf "$backup_dir/data.tar.gz" data/ 2>/dev/null || true
    
    log "INFO" "✅ Backup created: $backup_dir"
}

# Main command handler
main() {
    local command=${1:-help}
    
    case "$command" in
        init)
            init
            ;;
        start|up)
            init
            start
            ;;
        stop|down)
            stop
            ;;
        restart)
            restart
            ;;
        health|healthcheck)
            health
            ;;
        logs)
            logs "${2:-}"
            ;;
        status|ps)
            status
            ;;
        backup)
            backup
            ;;
        help|--help|-h)
            echo "Usage: $0 {init|start|stop|restart|health|logs|status|backup|help}"
            echo ""
            echo "Commands:"
            echo "  init      - Initialize system"
            echo "  start     - Start all services"
            echo "  stop      - Stop all services"
            echo "  restart   - Restart all services"
            echo "  health    - Check system health"
            echo "  logs      - Show logs (optionally for specific service)"
            echo "  status    - Show service status"
            echo "  backup    - Create backup"
            echo "  help      - Show this help"
            ;;
        *)
            echo "Unknown command: $command"
            echo "Use '$0 help' for usage information"
            exit 1
            ;;
    esac
}

# Run main function
main "$@"
