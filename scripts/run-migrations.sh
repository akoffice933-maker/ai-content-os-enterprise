#!/bin/bash
# Скрипт для ручного запуска миграций базы данных
# Используется если миграции не выполнились автоматически

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

# Проверка .env
if [ ! -f .env ]; then
    echo "❌ Файл .env не найден!"
    echo "Скопируйте .env.example в .env и настройте его"
    exit 1
fi

# Загрузка переменных из .env
export $(grep -v '^#' .env | xargs)

DB_USER=${DB_USER:-aicontentos}
DB_NAME=${DB_NAME:-aicontentos}
MIGRATIONS_DIR="database/migrations"

echo "📋 Запуск миграций базы данных"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

# Проверка доступности PostgreSQL
echo "⏳ Проверка доступности PostgreSQL..."
MAX_RETRIES=10
for i in $(seq 1 $MAX_RETRIES); do
    if docker compose exec -T postgres pg_isready -U "$DB_USER" > /dev/null 2>&1; then
        echo "✅ PostgreSQL доступен"
        break
    fi
    if [ $i -eq $MAX_RETRIES ]; then
        echo "❌ PostgreSQL недоступен!"
        echo "Запустите: docker compose up -d postgres"
        exit 1
    fi
    echo "  Попытка $i/$MAX_RETRIES..."
    sleep 2
done

# Запуск миграций
if [ ! -d "$MIGRATIONS_DIR" ]; then
    echo "❌ Директория миграций не найдена: $MIGRATIONS_DIR"
    exit 1
fi

MIGRATION_COUNT=0
SUCCESS_COUNT=0
FAILED_COUNT=0

for migration in $(ls -1 "$MIGRATIONS_DIR"/*.sql 2>/dev/null | sort -V); do
    migration_name=$(basename "$migration")
    MIGRATION_COUNT=$((MIGRATION_COUNT + 1))
    
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "📄 [$MIGRATION_COUNT] Выполнение: $migration_name"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    
    if docker compose exec -T postgres psql -U "$DB_USER" -d "$DB_NAME" -f - < "$migration" 2>&1 | grep -v "NOTICE" | grep -v "already exists"; then
        echo "✅ $migration_name выполнен успешно"
        SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
    else
        # Проверяем, не была ли миграция уже выполнена
        if docker compose exec -T postgres psql -U "$DB_USER" -d "$DB_NAME" -f - < "$migration" 2>&1 | grep -q "already exists\|duplicate"; then
            echo "⚠️  $migration_name уже был выполнен (пропуск)"
            SUCCESS_COUNT=$((SUCCESS_COUNT + 1))
        else
            echo "❌ $migration_name завершился с ошибкой"
            FAILED_COUNT=$((FAILED_COUNT + 1))
        fi
    fi
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "📊 Итоги:"
echo "  Всего миграций: $MIGRATION_COUNT"
echo "  Успешно: $SUCCESS_COUNT"
echo "  Ошибок: $FAILED_COUNT"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

if [ $FAILED_COUNT -eq 0 ]; then
    echo "✅ Все миграции выполнены успешно!"
    exit 0
else
    echo "❌ Некоторые миграции завершились с ошибками"
    exit 1
fi
