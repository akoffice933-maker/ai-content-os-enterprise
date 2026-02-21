# AI Content OS Enterprise v1.0.1

Enterprise-платформа для автоматизации сбора, модерации и публикации новостного контента с интеграцией AI, этическими проверками, комплексным мониторингом и улучшенной безопасностью.

## 🚀 Features

- **AI-дайджесты**: Автоматическое создание дайджестов новостей с использованием OpenAI
- **Ethical Checks**: Встроенные проверки контента на этичность и достоверность
- **Grafana Dashboards**: Визуализация метрик производительности и использования
- **Cost Tracking**: Отслеживание расходов на AI-запросы с детальной аналитикой
- **Website Integration**: REST API и RSS feed для публикации новостей на сайт
- **Image Management**: Загрузка, AI-генерация и оптимизация изображений для новостей
- **Configurable Sources**: Гибкая настройка источников новостей и ключевых слов через API
- **Admin Panel**: Веб-интерфейс для управления источниками, ключевыми словами и настройками
- **SEO & Uniqueness**: Автоматическая проверка уникальности контента и SEO-анализ для продвижения
- **JWT Authentication**: Безопасная аутентификация для всех API endpoints
- **Rate Limiting**: Защита от DDoS и злоупотреблений
- **RBAC**: Ролевая модель доступа для enterprise-среды
- **Monitoring**: Полный стек мониторинга (Prometheus, Grafana, Loki)
- **Automated Backups**: Автоматические резервные копии БД и workflows
- **CI/CD**: Готовые pipelines для автоматического развертывания

## 📋 Требования

- **OS**: Ubuntu 22.04+ или Debian 11+
- **Docker**: 24.0+
- **Docker Compose**: v2.0+
- **RAM**: 4+ GB (рекомендуется 8+ GB)
- **CPU**: 2+ ядра
- **Disk**: 50+ GB SSD
- **Domain**: Доменное имя (для SSL)

## 🏃 Quick Start

### Локальный запуск (для разработки)

**Самый быстрый способ:**

```bash
git clone <repository-url>
cd ai-content-os-enterprise
cp .env.example .env
# Отредактируйте .env (минимум: DB_PASSWORD, OPENAI_API_KEY)
chmod +x scripts/local-start.sh
./scripts/local-start.sh
```

Откройте: **http://localhost:5678**

📖 Подробнее: [QUICKSTART.md](QUICKSTART.md) | [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md)

### Production развертывание

### 1. Клонирование репозитория

```bash
git clone <repository-url>
cd ai-content-os-enterprise
```

### 2. Настройка окружения

```bash
cp .env.example .env
nano .env  # Отредактируйте переменные окружения
```

**Обязательные переменные:**
- `DB_PASSWORD` - пароль для PostgreSQL (⚠️ **ОБЯЗАТЕЛЬНО измените!**)
- `OPENAI_API_KEY` - API ключ OpenAI
- `JWT_SECRET` - секрет для JWT токенов (минимум 32 символа, ⚠️ **ОБЯЗАТЕЛЬНО измените!**)
- `ADMIN_USERNAME` - имя пользователя для Admin Panel (по умолчанию: admin)
- `ADMIN_PASSWORD` - пароль для Admin Panel (⚠️ **ОБЯЗАТЕЛЬНО измените!**)
- `DOMAIN` - ваш домен (для production)
- `ENCRYPTION_KEY` - 32-символьный ключ шифрования (⚠️ **ОБЯЗАТЕЛЬНО измените!**)
- `TELEGRAM_BOT_TOKEN` - токен Telegram бота (опционально, для алертов)

**⚠️ КРИТИЧЕСКИ ВАЖНО:** Все секреты в `.env.example` - это **примеры**!  
**ОБЯЗАТЕЛЬНО сгенерируйте новые секреты перед production:**

```bash
# Автоматическая генерация
chmod +x scripts/generate-secrets.sh
./scripts/generate-secrets.sh >> .env

# Или вручную
openssl rand -hex 32  # для JWT_SECRET
openssl rand -base64 24  # для DB_PASSWORD
openssl rand -hex 16  # для ENCRYPTION_KEY
```

### 3. Запуск платформы

```bash
# Используя Makefile
make up

# Или напрямую
./scripts/entrypoint.sh start
```

### 4. Доступ к сервисам

- **n8n**: `https://your-domain.com` или `http://localhost:5678`
- **Admin Panel**: `https://your-domain.com/admin/` или `http://localhost/admin/` (требует логин)
- **API Documentation**: `https://your-domain.com/docs` или `http://localhost/docs` (Swagger UI)
- **Grafana**: `https://your-domain.com/grafana` (admin/admin)
- **Prometheus**: `https://your-domain.com/prometheus`

📖 Подробнее: [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md)

## 📁 Структура проекта

```
ai-content-os-enterprise/
├── database/
│   └── migrations/          # SQL миграции БД
├── workflows/               # n8n workflows (JSON)
├── scripts/                 # Утилиты и скрипты
│   ├── entrypoint.sh        # Главный entrypoint
│   ├── error_handler.sh     # Обработка ошибок
│   └── ...
├── config/
│   ├── nginx/              # Конфигурация Nginx
│   └── ssl/                # SSL сертификаты
├── docs/
│   └── openapi.yaml        # OpenAPI спецификация
├── .github/
│   └── workflows/          # CI/CD pipelines
├── docker-compose.yml       # Основной стек
├── docker-compose.grafana.yml  # Мониторинг
├── docker-compose.logging.yml  # Логирование
├── Dockerfile.prod         # Production образ
├── Makefile                # Команды управления
└── README.md
```

## 🔧 Команды управления

```bash
# Запуск всех сервисов
make up

# Остановка всех сервисов
make down

# Перезапуск
make restart

# Просмотр логов
make logs

# Запуск тестов
make test

# Запуск E2E теста (полный цикл)
make e2e-test

# Создание резервной копии
make backup

# Развертывание на production
make deploy
```

## 🗄️ База данных

### Миграции

Миграции выполняются автоматически при первом запуске. Для ручного запуска:

```bash
docker compose exec postgres psql -U aicontentos -d aicontentos -f /docker-entrypoint-initdb.d/migrations/001_initial_schema.sql
```

### Структура БД

- `news` - таблица новостей
- `ai_api_usage` - использование AI API
- `ai_cost_tracking` - отслеживание расходов
- `workflow_executions` - выполнение workflows
- `users` - пользователи системы

## 🔐 Безопасность

1. **JWT Authentication**: Все API защищены JWT токенами
2. **Admin Panel Security**: Требует аутентификации для доступа
3. **Rate Limiting**: Защита от DDoS (Flask-Limiter + Nginx)
4. **CORS**: Настроены ограничения origins
5. **SSL/TLS**: Автоматическая настройка через Let's Encrypt
6. **Encryption**: Все чувствительные данные шифруются
7. **Firewall**: Настроен UFW с минимальными правилами
8. **Secrets**: Хранятся в `.env` (не коммитятся в Git)
9. **Security Scanning**: Trivy в CI/CD pipeline

## 📊 Мониторинг

### Grafana Dashboards

- **System Metrics**: CPU, RAM, Disk, Network
- **Application Metrics**: n8n executions, API calls
- **Cost Tracking**: AI API расходы по времени
- **Error Rates**: Частота ошибок и алерты

### Prometheus Metrics

- `n8n_executions_total` - общее количество выполнений
- `ai_api_calls_total` - количество AI API вызовов
- `ai_cost_usd` - стоимость AI запросов в USD
- `http_requests_total` - HTTP запросы

## 🚨 Troubleshooting

### Проблема: Сервисы не запускаются

```bash
# Проверьте логи
docker compose logs

# Проверьте статус
docker compose ps

# Пересоздайте контейнеры
docker compose down -v
docker compose up -d
```

### Проблема: n8n не подключается к БД

```bash
# Проверьте переменные окружения
docker compose exec n8n env | grep DB_

# Проверьте доступность PostgreSQL
docker compose exec n8n ping postgres
```

### Проблема: SSL сертификат не генерируется

```bash
# Проверьте DNS записи
nslookup your-domain.com

# Проверьте порты
ufw status
netstat -tulpn | grep :80
netstat -tulpn | grep :443
```

## 📚 Документация

### Основные документы
- [COMPREHENSIVE_ANALYSIS.md](COMPREHENSIVE_ANALYSIS.md) - **подробный анализ проекта** (рекомендуется для полного понимания)
- [CRITICAL_FIXES.md](CRITICAL_FIXES.md) - **критические исправления для production** ⚠️
- [PROJECT_SUMMARY.md](PROJECT_SUMMARY.md) - итоговый обзор проекта
- [FINAL_STATUS.md](FINAL_STATUS.md) - финальный статус и готовность
- [FINAL_IMPROVEMENTS.md](FINAL_IMPROVEMENTS.md) - финальные улучшения
- [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md) - чек-лист для production
- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) - демо-скрипт для инвесторов

### Руководства
- [QUICKSTART.md](QUICKSTART.md) - быстрый старт
- [docs/LOCAL_SETUP.md](docs/LOCAL_SETUP.md) - локальная установка
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - production развертывание
- [docs/SECURITY_IMPROVEMENTS.md](docs/SECURITY_IMPROVEMENTS.md) - безопасность
- [docs/WEBHOOK_EXAMPLES.md](docs/WEBHOOK_EXAMPLES.md) - webhook примеры
- [docs/ADMIN_PANEL.md](docs/ADMIN_PANEL.md) - админ-панель
- [docs/SEO_UNIQUENESS.md](docs/SEO_UNIQUENESS.md) - SEO и уникальность
- [docs/WEBSITE_INTEGRATION.md](docs/WEBSITE_INTEGRATION.md) - интеграция с сайтом
- [OpenAPI Specification](docs/openapi.yaml) - API спецификация

## 🤝 Contributing

1. Fork репозиторий
2. Создайте feature branch (`git checkout -b feature/amazing-feature`)
3. Commit изменения (`git commit -m 'Add amazing feature'`)
4. Push в branch (`git push origin feature/amazing-feature`)
5. Откройте Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [n8n](https://n8n.io) - Workflow automation platform
- [PostgreSQL](https://www.postgresql.org/) - Database
- [Grafana](https://grafana.com/) - Monitoring and visualization
- [Prometheus](https://prometheus.io/) - Metrics collection

## 📞 Support

Для вопросов и поддержки:
- Создайте Issue в репозитории
- Email: support@aicontentos.com
- Документация: [docs/](docs/)

---

---

## ⚠️ КРИТИЧЕСКИ ВАЖНО: Перед Production

**ОБЯЗАТЕЛЬНО выполните:**

1. **Сгенерируйте секреты:**
   ```bash
   chmod +x scripts/generate-secrets.sh
   ./scripts/generate-secrets.sh >> .env
   ```

2. **Измените пароли:**
   - `ADMIN_PASSWORD` - сильный пароль
   - `DB_PASSWORD` - сильный пароль
   - `JWT_SECRET` - минимум 32 символа

3. **Настройте домен:**
   - `DOMAIN` - ваш домен
   - `ALLOWED_ORIGINS` - только ваши домены

4. **Проверьте чек-лист:**
   - См. [PRODUCTION_CHECKLIST.md](PRODUCTION_CHECKLIST.md)

**⚠️ НИКОГДА не коммитьте `.env` в Git!**

---

**Версия**: 1.0.1  
**Последнее обновление**: 2024-01-XX  
**Статус**: ✅ 100% Production Ready (после настройки secrets)
