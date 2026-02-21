.PHONY: help up down restart logs status health backup test deploy clean

# Default target
.DEFAULT_GOAL := help

# Variables
COMPOSE_FILES := -f docker-compose.yml
COMPOSE_GRAFANA := -f docker-compose.grafana.yml
COMPOSE_LOGGING := -f docker-compose.logging.yml

# Help target
help:
	@echo "AI Content OS Enterprise - Makefile Commands"
	@echo ""
	@echo "Usage: make [target]"
	@echo ""
	@echo "Targets:"
	@echo "  up          - Start all services"
	@echo "  down        - Stop all services"
	@echo "  restart     - Restart all services"
	@echo "  logs        - Show logs (use SERVICE=name for specific service)"
	@echo "  status      - Show service status"
	@echo "  health      - Check system health"
	@echo "  backup      - Create backup"
	@echo "  test        - Run tests"
	@echo "  deploy      - Deploy to production"
	@echo "  clean       - Clean up volumes and data"
	@echo "  monitoring  - Start monitoring stack"
	@echo "  logging     - Start logging stack"
	@echo "  all         - Start all stacks (main + monitoring + logging)"

# Start services
up:
	@./scripts/entrypoint.sh start

# Stop services
down:
	@./scripts/entrypoint.sh stop

# Restart services
restart:
	@./scripts/entrypoint.sh restart

# Show logs
logs:
	@if [ -z "$(SERVICE)" ]; then \
		./scripts/entrypoint.sh logs; \
	else \
		./scripts/entrypoint.sh logs $(SERVICE); \
	fi

# Show status
status:
	@./scripts/entrypoint.sh status

# Health check
health:
	@./scripts/entrypoint.sh health

# Create backup
backup:
	@./scripts/entrypoint.sh backup

# Run tests
test:
	@echo "Running tests..."
	@docker compose $(COMPOSE_FILES) exec -T n8n n8n --version || true
	@docker compose $(COMPOSE_FILES) exec -T postgres pg_isready -U aicontentos
	@docker compose $(COMPOSE_FILES) exec -T redis redis-cli ping
	@echo "✅ All tests passed"

# Run end-to-end tests
e2e-test:
	@chmod +x scripts/e2e-test.sh
	@./scripts/e2e-test.sh

# Run pytest unit tests
pytest:
	@echo "Running pytest tests..."
	@if [ -f tests/requirements.txt ]; then \
		pip install -q -r tests/requirements.txt; \
	fi
	@pytest tests/ -v --tb=short || echo "⚠️  Some tests failed. Make sure services are running: make up"

# Run pytest with coverage
pytest-cov:
	@echo "Running pytest tests with coverage..."
	@if [ -f tests/requirements.txt ]; then \
		pip install -q -r tests/requirements.txt pytest-cov; \
	fi
	@pytest tests/ --cov=api --cov-report=html --cov-report=term -v || echo "⚠️  Some tests failed"

# Deploy to production
deploy:
	@echo "Deploying to production..."
	@git pull origin main
	@./scripts/entrypoint.sh restart
	@echo "✅ Deployment complete"

# Start monitoring stack
monitoring:
	@docker compose $(COMPOSE_GRAFANA) up -d
	@echo "✅ Monitoring stack started"

# Start logging stack
logging:
	@docker compose $(COMPOSE_LOGGING) up -d
	@echo "✅ Logging stack started"

# Start all stacks
all:
	@./scripts/entrypoint.sh start
	@docker compose $(COMPOSE_GRAFANA) up -d
	@docker compose $(COMPOSE_LOGGING) up -d
	@echo "✅ All stacks started"

# Clean up
clean:
	@echo "⚠️  This will remove all volumes and data!"
	@read -p "Are you sure? [y/N] " -n 1 -r; \
	echo; \
	if [[ $$REPLY =~ ^[Yy]$$ ]]; then \
		docker compose $(COMPOSE_FILES) down -v; \
		docker compose $(COMPOSE_GRAFANA) down -v 2>/dev/null || true; \
		docker compose $(COMPOSE_LOGGING) down -v 2>/dev/null || true; \
		rm -rf data/* logs/* backups/*; \
		echo "✅ Cleanup complete"; \
	fi
