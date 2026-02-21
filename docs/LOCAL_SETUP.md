# Локальная установка и запуск

Руководство по быстрому запуску AI Content OS Enterprise на локальной машине для разработки и тестирования.

## Предварительные требования

- **Docker**: 24.0+ 
- **Docker Compose**: v2.0+
- **Операционная система**: Windows, macOS или Linux
- **Память**: минимум 4 GB RAM
- **Диск**: 10+ GB свободного места

## Быстрый старт (5 минут)

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd ai-content-os-enterprise
```

### 2. Настройка окружения

```bash
# Копируем пример конфигурации
cp .env.example .env

# Редактируем .env (минимум нужно установить)
nano .env  # или используйте любой редактор
```

**Минимальные настройки для локального запуска:**

```bash
# Обязательно измените:
DB_PASSWORD=your_secure_password_here
OPENAI_API_KEY=sk-your-openai-key-here

# Для локального запуска можно оставить:
DOMAIN=localhost
N8N_PROTOCOL=http
WEBHOOK_URL=http://localhost:5678
ENABLE_MONITORING=false
ENABLE_LOGGING=false
```

### 3. Запуск системы

**Вариант 1: Автоматический скрипт (рекомендуется)**

```bash
chmod +x scripts/local-start.sh
./scripts/local-start.sh
```

**Вариант 2: Ручной запуск**

```bash
# Создаем override для локальной разработки
cp docker-compose.override.yml.example docker-compose.override.yml

# Запускаем сервисы
docker compose up -d postgres redis

# Ждем готовности PostgreSQL
sleep 10

# Запускаем миграции
for file in database/migrations/*.sql; do
    docker compose exec -T postgres psql -U aicontentos -d aicontentos < "$file"
done

# Запускаем n8n
docker compose up -d n8n
```

### 4. Проверка запуска

```bash
# Проверка статуса
docker compose ps

# Проверка логов
docker compose logs -f n8n

# Проверка доступности
curl http://localhost:5678/healthz
```

## Доступ к сервисам

После запуска доступны:

- **n8n**: http://localhost:5678
  - Первый запуск: создайте учетную запись администратора
  - Импортируйте workflows из папки `workflows/`

- **PostgreSQL**: localhost:5432
  - Пользователь: `aicontentos`
  - База данных: `aicontentos`
  - Пароль: из `.env` файла

- **Redis**: localhost:6379
  - Пароль: не требуется (локально)

## Импорт workflows

### Через веб-интерфейс n8n:

1. Откройте http://localhost:5678
2. Войдите в систему
3. Нажмите "Workflows" → "Import from File"
4. Выберите файлы из папки `workflows/`:
   - `01_news_collection.json`
   - `02_ai_digest.json`

### Через API (автоматически):

```bash
# Скрипт для импорта workflows (требует настройки API ключа)
./scripts/import-workflows.sh
```

## Работа с базой данных

### Подключение к PostgreSQL

```bash
# Через docker compose
docker compose exec postgres psql -U aicontentos -d aicontentos

# Или через psql напрямую (если установлен)
psql -h localhost -U aicontentos -d aicontentos
```

### Просмотр таблиц

```sql
-- Список всех таблиц
\dt

-- Структура таблицы
\d pending_news

-- Примеры запросов
SELECT COUNT(*) FROM pending_news;
SELECT * FROM ai_api_usage ORDER BY request_timestamp DESC LIMIT 10;
```

### Ручной запуск миграций

Если миграции не выполнились автоматически:

```bash
# Запуск всех миграций
for file in database/migrations/*.sql; do
    echo "Running: $(basename $file)"
    docker compose exec -T postgres psql -U aicontentos -d aicontentos < "$file"
done
```

## Управление контейнерами

```bash
# Запуск всех сервисов
docker compose up -d

# Остановка всех сервисов
docker compose down

# Перезапуск конкретного сервиса
docker compose restart n8n

# Просмотр логов
docker compose logs -f n8n
docker compose logs -f postgres

# Очистка данных (⚠️ удалит все данные!)
docker compose down -v
```

## Решение проблем

### Проблема: Порты заняты

```bash
# Проверьте, что порты свободны
netstat -an | grep 5678  # n8n
netstat -an | grep 5432  # PostgreSQL
netstat -an | grep 6379  # Redis

# Измените порты в docker-compose.override.yml
```

### Проблема: Контейнеры не запускаются

```bash
# Проверьте логи
docker compose logs

# Проверьте .env файл
cat .env | grep -v "^#"

# Пересоздайте контейнеры
docker compose down -v
docker compose up -d
```

### Проблема: Миграции не выполняются

```bash
# Проверьте, что миграции в правильной директории
ls -la database/migrations/

# Запустите миграции вручную
docker compose exec postgres psql -U aicontentos -d aicontentos -f /docker-entrypoint-initdb.d/migrations/001_initial_schema.sql
```

### Проблема: n8n не подключается к БД

```bash
# Проверьте переменные окружения
docker compose exec n8n env | grep DB_

# Проверьте доступность PostgreSQL
docker compose exec n8n ping postgres

# Проверьте логи
docker compose logs n8n | grep -i error
```

## Разработка

### Горячая перезагрузка

Для разработки можно использовать volumes для перезагрузки кода:

```yaml
# docker-compose.override.yml
services:
  n8n:
    volumes:
      - ./workflows:/home/node/.n8n/workflows
      - ./data:/files
```

### Отладка

```bash
# Запуск в интерактивном режиме
docker compose run --rm n8n sh

# Выполнение команд внутри контейнера
docker compose exec n8n n8n --version
docker compose exec postgres psql -U aicontentos -d aicontentos -c "SELECT version();"
```

## Остановка и очистка

```bash
# Остановка без удаления данных
docker compose stop

# Остановка с удалением контейнеров
docker compose down

# Полная очистка (⚠️ удалит все данные!)
docker compose down -v
rm -rf data/* logs/* backups/*
```

## Следующие шаги

1. ✅ Система запущена локально
2. 📝 Настройте workflows в n8n
3. 🔑 Добавьте API ключи в .env
4. 🧪 Протестируйте workflows
5. 📊 Изучите структуру базы данных
6. 🚀 Готово к разработке!

## Полезные ссылки

- [Документация n8n](https://docs.n8n.io/)
- [PostgreSQL документация](https://www.postgresql.org/docs/)
- [Docker Compose документация](https://docs.docker.com/compose/)

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
