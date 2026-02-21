# 🔑 Настройка API ключей

Руководство по получению и настройке всех необходимых API ключей для AI Content OS Enterprise.

## 📋 Обязательные API ключи

### 1. OpenAI API Key ⭐ (ОБЯЗАТЕЛЬНО)

**Для чего:** AI-дайджесты, анализ контента, генерация текста

**Где получить:**
1. Перейдите на https://platform.openai.com/
2. Войдите или создайте аккаунт
3. Перейдите в раздел "API keys": https://platform.openai.com/api-keys
4. Нажмите "Create new secret key"
5. Скопируйте ключ (начинается с `sk-`)
6. ⚠️ **Сохраните ключ сразу** - его нельзя будет посмотреть повторно!

**Настройка в .env:**
```bash
OPENAI_API_KEY=sk-your-actual-key-here
OPENAI_MODEL=gpt-4  # или gpt-3.5-turbo для экономии
```

**Стоимость:**
- GPT-4: ~$0.03 за 1K токенов (вход) / ~$0.06 (выход)
- GPT-3.5-turbo: ~$0.0015 за 1K токенов
- Минимум для начала: $5-10

**Полезные ссылки:**
- [OpenAI Pricing](https://openai.com/pricing)
- [OpenAI API Documentation](https://platform.openai.com/docs)

---

## 🔵 Опциональные API ключи

### 2. Telegram Bot Token (для уведомлений)

**Для чего:** Отправка уведомлений, алертов, дайджестов в Telegram

**Где получить:**
1. Откройте Telegram и найдите [@BotFather](https://t.me/botfather)
2. Отправьте команду `/newbot`
3. Следуйте инструкциям (укажите имя и username бота)
4. BotFather вернет токен (формат: `123456789:ABCdefGHIjklMNOpqrsTUVwxyz`)
5. Сохраните токен

**Настройка в .env:**
```bash
TELEGRAM_BOT_TOKEN=123456789:ABCdefGHIjklMNOpqrsTUVwxyz
TELEGRAM_CHAT_ID=your-chat-id  # Получите через @userinfobot
```

**Как получить Chat ID:**
1. Напишите боту [@userinfobot](https://t.me/userinfobot)
2. Он вернет ваш Chat ID
3. Или используйте [@getidsbot](https://t.me/getidsbot)

**Стоимость:** Бесплатно

---

### 3. News API Key (для сбора новостей)

**Для чего:** Сбор новостей из различных источников

**Где получить:**
1. Перейдите на https://newsapi.org/
2. Зарегистрируйтесь (бесплатно)
3. Перейдите в "API Keys"
4. Скопируйте ключ

**Настройка в .env:**
```bash
NEWS_API_KEY=your-news-api-key-here
```

**Стоимость:**
- Free tier: 100 запросов/день
- Developer: $449/месяц (250,000 запросов/день)

**Альтернативы:**
- [NewsData.io](https://newsdata.io/) - бесплатный tier
- [Currents API](https://currentsapi.services/) - бесплатный tier
- RSS feeds (не требуют API ключа)

---

### 4. RSS Feeds (не требуют API ключа)

**Для чего:** Сбор новостей из RSS лент

**Настройка:** Просто укажите URL RSS лент в workflows

**Примеры:**
- BBC: `http://feeds.bbci.co.uk/news/rss.xml`
- Reuters: `https://www.reuters.com/rssFeed/worldNews`
- РИА Новости: `https://ria.ru/export/rss2/index.xml`

---

## 🔐 Безопасность API ключей

### ✅ Правила безопасности:

1. **Никогда не коммитьте `.env` в Git**
   - Файл уже в `.gitignore`
   - Проверьте: `git status` не должен показывать `.env`

2. **Используйте разные ключи для dev/prod**
   - Создайте отдельные ключи для тестирования
   - В production используйте ключи с ограничениями

3. **Ограничьте права API ключей:**
   - OpenAI: установите лимиты расходов
   - Telegram: используйте только необходимые права бота

4. **Регулярно ротируйте ключи:**
   - Меняйте ключи каждые 3-6 месяцев
   - Немедленно отзовите скомпрометированные ключи

---

## 💰 Управление расходами

### OpenAI Cost Tracking

Система автоматически отслеживает расходы через таблицу `ai_cost_tracking`.

**Проверка расходов:**
```sql
-- Текущие расходы за день
SELECT * FROM ai_cost_daily 
WHERE date = CURRENT_DATE;

-- Расходы за месяц
SELECT * FROM ai_cost_monthly 
WHERE year = EXTRACT(YEAR FROM CURRENT_DATE) 
  AND month = EXTRACT(MONTH FROM CURRENT_DATE);
```

**Настройка алертов:**
```bash
# В .env
AI_COST_ALERT_THRESHOLD=100  # USD
```

### Установка лимитов в OpenAI:

1. Перейдите на https://platform.openai.com/account/billing/limits
2. Установите hard limit (максимальная сумма)
3. Установите soft limit (предупреждение)

---

## 🧪 Тестирование API ключей

### Проверка OpenAI:

```bash
# Через curl
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"

# Или через Python
python3 -c "
import os
from openai import OpenAI
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
print(client.models.list())
"
```

### Проверка Telegram:

```bash
# Проверка бота
curl "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/getMe"

# Отправка тестового сообщения
curl -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
  -d "chat_id=$TELEGRAM_CHAT_ID" \
  -d "text=Test message"
```

---

## 📝 Минимальная конфигурация для локального запуска

Для быстрого старта достаточно:

```bash
# .env - минимальная конфигурация
DB_PASSWORD=your_secure_password
OPENAI_API_KEY=sk-your-key-here

# Остальное можно оставить по умолчанию
DOMAIN=localhost
N8N_PROTOCOL=http
WEBHOOK_URL=http://localhost:5678
```

---

## 🚀 Production конфигурация

Для production добавьте все ключи:

```bash
# Обязательные
DB_PASSWORD=very_secure_password_here
OPENAI_API_KEY=sk-production-key
ENCRYPTION_KEY=32-char-random-string
JWT_SECRET=32-char-random-string
DOMAIN=your-domain.com

# Опциональные (рекомендуется)
TELEGRAM_BOT_TOKEN=your-bot-token
TELEGRAM_CHAT_ID=your-chat-id
NEWS_API_KEY=your-news-api-key

# Мониторинг
GRAFANA_ADMIN_PASSWORD=secure-password
```

---

## 🔄 Генерация случайных ключей

```bash
# ENCRYPTION_KEY (32 символа)
openssl rand -base64 32 | tr -d '\n'

# JWT_SECRET (32+ символов)
openssl rand -base64 32 | tr -d '\n'

# DB_PASSWORD (16 символов)
openssl rand -base64 16 | tr -d '\n'
```

---

## 📞 Поддержка

Если возникли проблемы с API ключами:

1. Проверьте правильность ключа (нет лишних пробелов)
2. Убедитесь, что ключ активен (не истек, не отозван)
3. Проверьте лимиты использования
4. Проверьте баланс (для платных API)

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
