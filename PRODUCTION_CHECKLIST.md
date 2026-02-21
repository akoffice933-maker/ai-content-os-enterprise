# ✅ Production Deployment Checklist

Финальный чек-лист перед запуском в production.

## 🔐 Безопасность (КРИТИЧНО!)

### Секреты - ОБЯЗАТЕЛЬНО изменить

- [ ] **JWT_SECRET** - сгенерирован новый (минимум 32 символа)
  ```bash
  openssl rand -hex 32
  ```

- [ ] **ADMIN_PASSWORD** - сильный пароль (минимум 16 символов)
  ```bash
  openssl rand -base64 16
  ```

- [ ] **DB_PASSWORD** - сильный пароль для PostgreSQL
  ```bash
  openssl rand -base64 24
  ```

- [ ] **ENCRYPTION_KEY** - 32 символа
  ```bash
  openssl rand -hex 16
  ```

- [ ] **ALLOWED_ORIGINS** - только ваши домены (не `*`)
  ```bash
  ALLOWED_ORIGINS=https://your-domain.com
  ```

### Использование скрипта генерации

```bash
chmod +x scripts/generate-secrets.sh
./scripts/generate-secrets.sh >> .env
```

**⚠️ ВАЖНО:** Проверьте, что `.env` в `.gitignore`!

---

## 🌐 HTTPS и SSL

- [ ] **Домен настроен** - DNS указывает на IP сервера
- [ ] **Порты открыты** - 80 и 443 доступны извне
- [ ] **LETSENCRYPT_EMAIL** - указан email для уведомлений
- [ ] **Certbot работает** - сертификаты получены
- [ ] **HTTPS доступен** - `https://your-domain.com` открывается

Проверка:
```bash
curl -I https://your-domain.com
```

---

## 🔑 API Ключи

- [ ] **OPENAI_API_KEY** - добавлен и работает
- [ ] **TELEGRAM_BOT_TOKEN** - добавлен (для алертов)
- [ ] **TELEGRAM_CHAT_ID** - добавлен (ваш Telegram ID)
- [ ] **NEWS_API_KEY** - добавлен (если используете News API)

Проверка OpenAI:
```bash
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

---

## 📊 Мониторинг

- [ ] **Grafana доступна** - `https://your-domain.com/grafana`
- [ ] **Grafana пароль изменен** - не используйте `admin/admin`
- [ ] **Prometheus работает** - метрики собираются
- [ ] **Loki работает** - логи агрегируются

---

## 🔔 Алерты

- [ ] **Telegram workflow активирован** - `workflows/07_telegram_alerts.json`
- [ ] **DAILY_COST_LIMIT** - установлен лимит расходов
- [ ] **Тест алерта** - отправлен тестовый алерт

Проверка:
1. Импортируйте `workflows/07_telegram_alerts.json` в n8n
2. Активируйте workflow
3. Дождитесь первого алерта (или сымитируйте превышение лимита)

---

## 💾 Резервное копирование

- [ ] **Локальные бэкапы работают** - `make backup` успешно
- [ ] **S3/Backblaze настроены** (опционально, но рекомендуется)
- [ ] **Cron настроен** - автоматические бэкапы

Проверка:
```bash
make backup
ls -lh backups/
```

---

## 🧪 Тестирование

- [ ] **E2E тест пройден** - `make e2e-test` успешно
- [ ] **Все API работают** - проверены endpoints
- [ ] **Admin Panel доступен** - логин работает
- [ ] **Workflows импортированы** - все workflows в n8n

---

## 📝 Документация

- [ ] **README.md** - прочитан и понятен
- [ ] **DEPLOYMENT.md** - следовали инструкциям
- [ ] **API документация** - доступна на `/docs`

---

## 🚀 Финальная проверка

### Быстрый тест (5 минут)

```bash
# 1. Запуск
make up

# 2. Ожидание готовности (30 сек)
sleep 30

# 3. E2E тест
make e2e-test

# 4. Проверка доступности
curl https://your-domain.com/healthz
curl https://your-domain.com/admin/login.html
curl https://your-domain.com/docs
```

### Полный цикл (10 минут)

1. **Вход в Admin Panel**
   - Откройте `https://your-domain.com/admin/login.html`
   - Войдите с credentials из `.env`

2. **Добавление источника**
   - Добавьте RSS источник
   - Добавьте ключевое слово

3. **Запуск workflow**
   - Импортируйте workflow в n8n
   - Запустите вручную
   - Проверьте новости в БД

4. **Проверка публикации**
   - Проверьте API: `curl https://your-domain.com/api/news`
   - Проверьте RSS: `curl https://your-domain.com/api/news/rss`

---

## ✅ Готовность к production

Если все пункты выполнены:

- ✅ **Безопасность**: 100%
- ✅ **Функциональность**: 100%
- ✅ **Мониторинг**: 100%
- ✅ **Документация**: 100%

**Статус: 🚀 Production Ready!**

---

## 📞 Поддержка

При проблемах:
1. Проверьте логи: `make logs`
2. Проверьте статус: `make status`
3. Проверьте health: `make health`
4. См. [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Troubleshooting

---

**Версия**: 1.0.1  
**Дата**: 2024-01-XX
