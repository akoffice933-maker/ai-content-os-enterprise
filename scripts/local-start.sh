#!/bin/bash
# Быстрый локальный запуск AI Content OS Enterprise
# Упрощенная версия для разработки

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR/.."

echo "🚀 Локальный запуск AI Content OS Enterprise"
echo ""

# Проверка Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен!"
    exit 1
fi

if ! docker compose version &> /dev/null && ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен!"
    exit 1
fi

# Создание .env если не существует
if [ ! -f .env ]; then
    echo "📝 Создание .env из .env.example..."
    cp .env.example .env
    
    # Установка значений по умолчанию для локального запуска
    sed -i.bak 's/DOMAIN=.*/DOMAIN=localhost/' .env
    sed -i.bak 's/N8N_PROTOCOL=.*/N8N_PROTOCOL=http/' .env
    sed -i.bak 's/WEBHOOK_URL=.*/WEBHOOK_URL=http:\/\/localhost:5678/' .env
    sed -i.bak 's/ENABLE_MONITORING=.*/ENABLE_MONITORING=false/' .env
    sed -i.bak 's/ENABLE_LOGGING=.*/ENABLE_LOGGING=false/' .env
    
    rm -f .env.bak
    echo "✅ .env создан с настройками для локального запуска"
    echo "⚠️  Пожалуйста, отредактируйте .env и установите DB_PASSWORD и OPENAI_API_KEY"
fi

# Создание необходимых директорий
mkdir -p backups/postgres backups/workflows logs/n8n logs/nginx data

# Создание docker-compose.override.yml если не существует
if [ ! -f docker-compose.override.yml ]; then
    if [ -f docker-compose.override.yml.example ]; then
        cp docker-compose.override.yml.example docker-compose.override.yml
        echo "✅ docker-compose.override.yml создан"
    fi
fi

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
docker compose down 2>/dev/null || true

# Запуск сервисов
echo "🚀 Запуск сервисов..."
docker compose up -d postgres redis

# Ожидание готовности PostgreSQL
echo "⏳ Ожидание готовности PostgreSQL..."
MAX_RETRIES=30
for i in $(seq 1 $MAX_RETRIES); do
    if docker compose exec -T postgres pg_isready -U aicontentos > /dev/null 2>&1; then
        echo "✅ PostgreSQL готов"
        break
    fi
    if [ $i -eq $MAX_RETRIES ]; then
        echo "❌ PostgreSQL не запустился за $MAX_RETRIES попыток"
        exit 1
    fi
    echo "  Попытка $i/$MAX_RETRIES..."
    sleep 2
done

# Запуск миграций
echo "📋 Запуск миграций базы данных..."
if [ -d "database/migrations" ]; then
    for migration in $(ls -1 database/migrations/*.sql 2>/dev/null | sort -V); do
        migration_name=$(basename "$migration")
        echo "  Выполнение: $migration_name"
        docker compose exec -T postgres psql -U aicontentos -d aicontentos < "$migration" 2>&1 | grep -v "NOTICE" || true
    done
    echo "✅ Миграции выполнены"
fi

# Запуск n8n
echo "🚀 Запуск n8n..."
docker compose up -d n8n

# Ожидание готовности n8n
echo "⏳ Ожидание готовности n8n..."
MAX_RETRIES=30
for i in $(seq 1 $MAX_RETRIES); do
    if curl -f -s http://localhost:5678/healthz > /dev/null 2>&1; then
        echo "✅ n8n готов"
        break
    fi
    if [ $i -eq $MAX_RETRIES ]; then
        echo "⚠️  n8n не отвечает, но контейнер запущен"
        break
    fi
    echo "  Попытка $i/$MAX_RETRIES..."
    sleep 3
done

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "✅ AI Content OS Enterprise запущен локально!"
echo ""
echo "📊 Доступные сервисы:"
echo "  • n8n:        http://localhost:5678"
echo "  • PostgreSQL: localhost:5432"
echo "  • Redis:      localhost:6379"
echo ""
echo "📝 Полезные команды:"
echo "  • Просмотр логов:    docker compose logs -f"
echo "  • Остановка:        docker compose down"
echo "  • Перезапуск:       docker compose restart"
echo "  • Статус:           docker compose ps"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
