# 🚀 Быстрый старт для локального запуска

Минимальные шаги для запуска AI Content OS Enterprise на вашем компьютере.

## ⚡ 3 шага до запуска

### Шаг 1: Подготовка (30 секунд)

```bash
# Клонируйте репозиторий
git clone <repository-url>
cd ai-content-os-enterprise

# Создайте .env файл
cp .env.example .env
```

### Шаг 2: Настройка .env (1 минута)

Откройте `.env` и установите минимум:

```bash
DB_PASSWORD=my_secure_password_123
OPENAI_API_KEY=sk-your-key-here
```

Остальное можно оставить по умолчанию для локального запуска.

### Шаг 3: Запуск (2 минуты)

```bash
# Сделайте скрипт исполняемым (Linux/macOS)
chmod +x scripts/local-start.sh

# Запустите
./scripts/local-start.sh
```

Или вручную:

```bash
docker compose up -d
./scripts/run-migrations.sh
```

## ✅ Готово!

Откройте в браузере: **http://localhost:5678**

## 📝 Что дальше?

1. Создайте учетную запись в n8n (первый вход)
2. Импортируйте workflows из папки `workflows/`
3. Настройте API ключи в n8n
4. Начните разработку!

## 🆘 Проблемы?

- **Порты заняты?** Измените порты в `docker-compose.override.yml`
- **Миграции не выполнились?** Запустите `./scripts/run-migrations.sh`
- **Контейнеры не стартуют?** Проверьте `docker compose logs`

Подробнее: [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md)
