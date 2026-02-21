# Deployment Guide

Полное руководство по развертыванию AI Content OS Enterprise на production сервере.

## Предварительные требования

### Сервер

- **OS**: Ubuntu 22.04 LTS или Debian 11+
- **CPU**: 2+ ядра (рекомендуется 4+)
- **RAM**: 4+ GB (рекомендуется 8+ GB)
- **Disk**: 50+ GB SSD
- **Network**: Статический IP и доменное имя

### Программное обеспечение

- Docker 24.0+
- Docker Compose v2.0+
- Git
- UFW (firewall)

## Шаг 1: Подготовка сервера

### 1.1 Обновление системы

```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git nano htop ufw
```

### 1.2 Установка Docker

```bash
# Удаляем старые версии
sudo apt remove docker docker-engine docker.io containerd runc -y

# Устанавливаем Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Добавляем пользователя в группу docker
sudo usermod -aG docker $USER
newgrp docker

# Устанавливаем Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Проверяем установку
docker --version
docker compose version
```

### 1.3 Настройка Firewall

```bash
sudo ufw allow 22/tcp    # SSH
sudo ufw allow 80/tcp    # HTTP
sudo ufw allow 443/tcp   # HTTPS
sudo ufw enable
sudo ufw status
```

## Шаг 2: Развертывание приложения

### 2.1 Клонирование репозитория

```bash
cd /opt
sudo git clone <repository-url> aicontentos
cd aicontentos
sudo chown -R $USER:$USER .
```

### 2.2 Настройка окружения

```bash
cp .env.example .env
nano .env
```

**Обязательно настройте:**
- `DOMAIN` - ваш домен
- `DB_PASSWORD` - сильный пароль для PostgreSQL
- `ENCRYPTION_KEY` - 32-символьный случайный ключ
- `JWT_SECRET` - 32+ символьный секрет
- `OPENAI_API_KEY` - ваш OpenAI API ключ

**Генерация ключей:**
```bash
# Генерация ENCRYPTION_KEY
openssl rand -base64 32 | tr -d '\n'

# Генерация JWT_SECRET
openssl rand -base64 32 | tr -d '\n'

# Генерация DB_PASSWORD
openssl rand -base64 16 | tr -d '\n'
```

### 2.3 Создание необходимых директорий

```bash
mkdir -p backups/postgres backups/workflows logs/n8n logs/nginx data
```

### 2.4 Настройка Nginx конфигурации

Отредактируйте `config/nginx/sites/aicontentos.conf` и замените `${DOMAIN}` на ваш домен:

```bash
sed -i "s/\${DOMAIN}/your-domain.com/g" config/nginx/sites/aicontentos.conf
```

## Шаг 3: Запуск системы

### 3.1 Первый запуск

```bash
# Инициализация
./scripts/entrypoint.sh init

# Запуск сервисов
make up
# или
./scripts/entrypoint.sh start
```

### 3.2 Проверка статуса

```bash
# Проверка статуса
make status

# Проверка здоровья
make health

# Просмотр логов
make logs
```

## Шаг 4: Настройка SSL

### 4.1 Получение сертификата Let's Encrypt

```bash
# Останавливаем nginx временно
docker compose stop nginx

# Получаем сертификат
docker run -it --rm \
  -v "$(pwd)/config/ssl:/etc/letsencrypt" \
  -v "$(pwd)/config/nginx/sites:/etc/nginx/conf.d" \
  certbot/certbot certonly \
  --standalone \
  --agree-tos \
  --no-eff-email \
  --email admin@your-domain.com \
  -d your-domain.com

# Запускаем nginx обратно
docker compose start nginx
```

### 4.2 Автоматическое обновление сертификатов

Сертификаты автоматически обновляются через контейнер certbot в docker-compose.yml.

## Шаг 5: Настройка мониторинга (опционально)

### 5.1 Включение мониторинга

В `.env` установите:
```bash
ENABLE_MONITORING=true
```

Запустите:
```bash
make monitoring
```

### 5.2 Доступ к Grafana

- URL: `https://your-domain.com/grafana`
- Логин: `admin`
- Пароль: значение из `GRAFANA_ADMIN_PASSWORD` в `.env`

## Шаг 6: Настройка резервного копирования

### 6.1 Ручной бэкап

```bash
make backup
```

### 6.2 Автоматический бэкап (cron)

Добавьте в crontab:
```bash
# Ежедневный бэкап в 2:00
0 2 * * * cd /opt/aicontentos && ./scripts/backup.sh
```

### 6.3 Облачное резервное копирование (S3/Backblaze)

**Настройка S3:**

Добавьте в `.env`:
```bash
AWS_S3_BUCKET=your-backup-bucket
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
```

**Настройка Backblaze B2:**

Добавьте в `.env`:
```bash
B2_BUCKET=your-bucket-name
B2_APPLICATION_KEY_ID=your-key-id
B2_APPLICATION_KEY=your-application-key
```

Бэкапы автоматически загружаются в облако после создания локальной копии.

---

## Шаг 7: Настройка HTTPS (Let's Encrypt)

### 7.1 Автоматическая настройка

Certbot уже настроен в `docker-compose.yml` и автоматически:
- Получает сертификаты при первом запуске
- Обновляет сертификаты каждые 12 часов
- Работает через HTTP-01 challenge

**Требования:**
- Домен должен указывать на IP сервера
- Порты 80 и 443 должны быть открыты
- Email для уведомлений (LETSENCRYPT_EMAIL в .env)

### 7.2 Ручная настройка (если автоматическая не сработала)

```bash
# Временно остановите nginx
docker compose stop nginx

# Получите сертификат
docker compose run --rm certbot certonly \
  --webroot \
  --webroot-path=/var/www/certbot \
  --email ${LETSENCRYPT_EMAIL} \
  --agree-tos \
  --no-eff-email \
  -d ${DOMAIN}

# Запустите nginx
docker compose start nginx
```

### 7.3 Проверка SSL

```bash
# Проверка сертификата
openssl s_client -connect ${DOMAIN}:443 -servername ${DOMAIN} < /dev/null

# Проверка через браузер
# Откройте https://your-domain.com
```

---

## Шаг 8: Настройка алертов

### 8.1 Telegram алерты

1. Создайте бота через [@BotFather](https://t.me/botfather)
2. Получите токен
3. Добавьте в `.env`:
   ```bash
   TELEGRAM_BOT_TOKEN=your-bot-token
   TELEGRAM_CHAT_ID=your-chat-id
   DAILY_COST_LIMIT=10  # Лимит в USD
   ```
4. Импортируйте workflow `workflows/07_telegram_alerts.json` в n8n
5. Активируйте workflow

**Алерты отправляются при:**
- Превышении дневного лимита расходов на AI
- Высокой частоте ошибок (>5 в час)
- Большом количестве неопубликованных новостей (>10 старше 24ч)

---

## Шаг 9: Финальная проверка

### 9.1 Запуск E2E теста

```bash
make e2e-test
```

Тест проверит:
- ✅ Все сервисы запущены
- ✅ API доступны
- ✅ Аутентификация работает
- ✅ База данных подключена
- ✅ SEO API работает

### 9.2 Проверка доступности

- **n8n**: `https://your-domain.com`
- **Admin Panel**: `https://your-domain.com/admin/`
- **API Docs**: `https://your-domain.com/docs`
- **Grafana**: `https://your-domain.com/grafana`

---

## ⚠️ КРИТИЧЕСКИ ВАЖНО: Безопасность

### Обязательно измените:

1. **JWT_SECRET** - сгенерируйте новый:
   ```bash
   openssl rand -hex 32
   ```

2. **ADMIN_PASSWORD** - используйте сильный пароль:
   ```bash
   openssl rand -base64 16
   ```

3. **DB_PASSWORD** - сильный пароль для PostgreSQL:
   ```bash
   openssl rand -base64 24
   ```

4. **ENCRYPTION_KEY** - 32 символа:
   ```bash
   openssl rand -hex 16
   ```

5. **ALLOWED_ORIGINS** - только ваши домены:
   ```bash
   ALLOWED_ORIGINS=https://your-domain.com,https://admin.your-domain.com
   ```

### Используйте скрипт генерации:

```bash
chmod +x scripts/generate-secrets.sh
./scripts/generate-secrets.sh >> .env
```

**⚠️ НИКОГДА не коммитьте `.env` в Git!**

---

## 🚨 Troubleshooting

### Проблема: SSL сертификат не генерируется

```bash
# Проверьте DNS
nslookup your-domain.com

# Проверьте порты
sudo ufw status
sudo netstat -tulpn | grep :80
sudo netstat -tulpn | grep :443

# Проверьте логи certbot
docker compose logs certbot
```

### Проблема: Алерты не приходят

1. Проверьте TELEGRAM_BOT_TOKEN
2. Проверьте TELEGRAM_CHAT_ID (получите через @userinfobot)
3. Проверьте активацию workflow в n8n
4. Проверьте логи: `docker compose logs n8n | grep telegram`

---

**Версия**: 1.0.1  
**Последнее обновление**: 2024-01-XX
```bash
crontab -e
```

Добавьте строку:
```
0 2 * * * cd /opt/aicontentos && ./scripts/backup.sh
```

## Шаг 7: Обновление системы

### 7.1 Обновление через Git

```bash
cd /opt/aicontentos
git pull origin main
make restart
```

### 7.2 Rolling update (zero-downtime)

```bash
./scripts/rolling-update.sh n8n
```

## Troubleshooting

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

### Проблема: n8n не подключается к БД

```bash
# Проверьте переменные окружения
docker compose exec n8n env | grep DB_

# Проверьте доступность PostgreSQL
docker compose exec n8n ping postgres

# Проверьте логи PostgreSQL
docker compose logs postgres
```

### Проблема: SSL сертификат не работает

```bash
# Проверьте DNS
nslookup your-domain.com

# Проверьте сертификаты
ls -la config/ssl/live/your-domain.com/

# Проверьте логи certbot
docker compose logs certbot
```

## Production Checklist

- [ ] Все пароли изменены на сильные
- [ ] SSL сертификаты настроены
- [ ] Firewall настроен
- [ ] Автоматические бэкапы настроены
- [ ] Мониторинг включен
- [ ] Логирование настроено
- [ ] Доменное имя настроено
- [ ] Health checks работают
- [ ] CI/CD настроен (если используется)

## Поддержка

При возникновении проблем:
1. Проверьте логи: `make logs`
2. Проверьте статус: `make status`
3. Проверьте здоровье: `make health`
4. Создайте Issue в репозитории
