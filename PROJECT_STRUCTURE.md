# Структура проекта AI Content OS Enterprise

## Обзор

Проект содержит **38 файлов** в следующей структуре:

## 📁 Структура директорий

```
ai-content-os-enterprise/
├── .github/
│   └── workflows/              # CI/CD pipelines (2 файла)
│       ├── ci.yml              # Continuous Integration
│       └── cd.yml              # Continuous Deployment
│
├── config/                     # Конфигурационные файлы
│   ├── grafana/
│   │   └── provisioning/       # Grafana provisioning (2 файла)
│   ├── loki/                   # Loki config (1 файл)
│   ├── nginx/                  # Nginx config (2 файла)
│   ├── prometheus/             # Prometheus config (1 файл)
│   └── promtail/               # Promtail config (1 файл)
│
├── database/
│   ├── migrations/             # SQL миграции (5 файлов)
│   │   ├── 000_init_migrations.sh
│   │   ├── 001_initial_schema.sql
│   │   ├── 002_ai_api_usage.sql
│   │   ├── 003_ai_cost_tracking.sql
│   │   └── 004_workflow_executions.sql
│   └── init.sh                 # Инициализация БД
│
├── docs/                       # Документация (2 файла)
│   ├── DEPLOYMENT.md           # Руководство по развертыванию
│   └── openapi.yaml            # OpenAPI спецификация
│
├── scripts/                    # Утилиты и скрипты
│   ├── lib/
│   │   └── error_handler.sh    # Библиотека обработки ошибок
│   ├── backup.sh               # Скрипт резервного копирования
│   ├── entrypoint.sh           # Главный entrypoint
│   ├── rolling-update.sh       # Rolling update
│   ├── setup-server.sh         # Настройка сервера
│   └── test-full-system.sh     # Тестирование системы
│
├── workflows/                  # n8n workflows (2 файла)
│   ├── 01_news_collection.json
│   └── 02_ai_digest.json
│
├── .dockerignore               # Docker ignore правила
├── .env.example                # Пример переменных окружения
├── .gitignore                  # Git ignore правила
├── CHANGELOG.md                # История изменений
├── CONTRIBUTING.md             # Руководство для контрибьюторов
├── docker-compose.yml          # Основной Docker Compose
├── docker-compose.grafana.yml  # Мониторинг стек
├── docker-compose.logging.yml  # Логирование стек
├── Dockerfile.prod             # Production Dockerfile
├── LICENSE                     # MIT License
├── Makefile                    # Команды управления
├── README.md                   # Основная документация
└── SECURITY.md                 # Политика безопасности
```

## 📊 Статистика файлов

### По типам:

- **Конфигурационные файлы**: 11
- **Скрипты**: 6
- **Миграции БД**: 5
- **Документация**: 4
- **Workflows**: 2
- **CI/CD**: 2
- **Docker Compose**: 3
- **Прочее**: 5

### По размеру:

- **Крупные файлы** (>5KB):
  - `scripts/entrypoint.sh` (8.2 KB)
  - `docs/DEPLOYMENT.md` (7.1 KB)
  - `README.md` (7.9 KB)
  - `database/migrations/003_ai_cost_tracking.sql` (4.5 KB)
  - `docs/openapi.yaml` (5.5 KB)

- **Средние файлы** (2-5KB):
  - `docker-compose.yml` (4.8 KB)
  - `config/nginx/sites/aicontentos.conf` (3.5 KB)
  - `scripts/lib/error_handler.sh` (4.3 KB)
  - `workflows/01_news_collection.json` (3.1 KB)
  - `Makefile` (2.9 KB)

## 🎯 Ключевые компоненты

### 1. Docker Compose файлы
- `docker-compose.yml` - основной стек (PostgreSQL, Redis, n8n, Nginx)
- `docker-compose.grafana.yml` - мониторинг (Prometheus, Grafana, Node Exporter)
- `docker-compose.logging.yml` - логирование (Loki, Promtail)

### 2. Скрипты управления
- `entrypoint.sh` - главный скрипт управления системой
- `error_handler.sh` - обработка ошибок и алертинг
- `backup.sh` - резервное копирование
- `setup-server.sh` - автоматическая настройка сервера

### 3. Миграции базы данных
- `001_initial_schema.sql` - базовая схема (новости, пользователи, модерация)
- `002_ai_api_usage.sql` - отслеживание использования AI API
- `003_ai_cost_tracking.sql` - агрегация расходов с триггерами
- `004_workflow_executions.sql` - отслеживание выполнения workflows

### 4. Конфигурации
- **Nginx**: обратный прокси, SSL, rate limiting
- **Prometheus**: сбор метрик
- **Grafana**: визуализация и дашборды
- **Loki/Promtail**: агрегация логов

### 5. CI/CD
- `ci.yml` - тестирование, валидация, security scanning
- `cd.yml` - автоматическое развертывание на production

## 🚀 Быстрый старт

```bash
# 1. Клонирование
git clone <repo-url>
cd ai-content-os-enterprise

# 2. Настройка
cp .env.example .env
nano .env  # Заполните переменные

# 3. Запуск
make up

# 4. Проверка
make health
```

## 📝 Следующие шаги

1. Настройте `.env` файл
2. Запустите `./scripts/setup-server.sh` (на сервере)
3. Выполните `make up` для запуска
4. Настройте SSL сертификаты
5. Включите мониторинг (опционально)

---

**Версия**: 1.0.0  
**Дата создания**: 2024-01-XX  
**Всего файлов**: 38
