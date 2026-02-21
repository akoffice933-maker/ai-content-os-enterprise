#!/bin/bash
# Database initialization script
# Runs all migrations in order

set -euo pipefail

DB_USER=${DB_USER:-aicontentos}
DB_NAME=${DB_NAME:-aicontentos}
MIGRATIONS_DIR="/docker-entrypoint-initdb.d/migrations"

echo "Running database migrations..."

# Wait for PostgreSQL to be ready
until pg_isready -U "$DB_USER" -d "$DB_NAME"; do
    echo "Waiting for PostgreSQL..."
    sleep 2
done

# Run migrations in order
for migration in $(ls -1 "$MIGRATIONS_DIR"/*.sql | sort); do
    echo "Running migration: $(basename $migration)"
    psql -U "$DB_USER" -d "$DB_NAME" -f "$migration"
done

echo "✅ All migrations completed"
