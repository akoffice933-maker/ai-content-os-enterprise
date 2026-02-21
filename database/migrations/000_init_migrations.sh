#!/bin/bash
# Migration runner - executes all migrations in order
# This script is called automatically by PostgreSQL init

set -euo pipefail

MIGRATIONS_DIR="/docker-entrypoint-initdb.d"
DB_USER=${POSTGRES_USER:-aicontentos}
DB_NAME=${POSTGRES_DB:-aicontentos}

echo "=========================================="
echo "Running database migrations..."
echo "=========================================="

# Wait for PostgreSQL to be ready
until pg_isready -U "$DB_USER" -d "$DB_NAME" > /dev/null 2>&1; do
    echo "Waiting for PostgreSQL to be ready..."
    sleep 2
done

echo "PostgreSQL is ready. Starting migrations..."

# Run migrations in numerical order
for migration in $(ls -1 "$MIGRATIONS_DIR"/*.sql 2>/dev/null | sort -V); do
    migration_name=$(basename "$migration")
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "Running: $migration_name"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    if psql -U "$DB_USER" -d "$DB_NAME" -f "$migration" -v ON_ERROR_STOP=1; then
        echo "✅ $migration_name completed successfully"
    else
        echo "❌ $migration_name failed!"
        exit 1
    fi
done

echo ""
echo "=========================================="
echo "✅ All migrations completed successfully!"
echo "=========================================="
