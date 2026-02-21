# ⚙️ Быстрый старт: Настройка источников новостей

## ✅ Что добавлено

1. **API для управления источниками** - добавление/удаление источников новостей
2. **API для ключевых слов** - настройка, что искать
3. **Таблицы БД** - хранение настроек
4. **Workflow** - автоматический сбор по настройкам

## 🚀 3 способа настроить поиск новостей

### Способ 1: Через API (рекомендуется)

```bash
# Добавить RSS источник
curl -X POST http://localhost/api/config/sources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "BBC News",
    "source_type": "rss",
    "source_url": "http://feeds.bbci.co.uk/news/rss.xml",
    "is_active": true
  }'

# Добавить ключевое слово
curl -X POST http://localhost/api/config/keywords \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "искусственный интеллект",
    "category": "technology",
    "priority": 10
  }'
```

### Способ 2: Через БД напрямую

```sql
-- Добавить источник
INSERT INTO news_sources (name, source_type, source_url, is_active)
VALUES ('TechCrunch', 'rss', 'https://techcrunch.com/feed/', true);

-- Добавить ключевое слово
INSERT INTO search_keywords (keyword, category, is_active)
VALUES ('машинное обучение', 'technology', true);
```

### Способ 3: Через n8n workflow

Импортируйте `workflows/01_news_collection_configured.json` - он автоматически использует настройки из БД.

## 📝 Минимальный пример

### JavaScript

```javascript
// Добавить источник
await fetch('/api/config/sources', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    name: 'My RSS Feed',
    source_type: 'rss',
    source_url: 'https://example.com/feed.xml',
    is_active: true
  })
});

// Добавить ключевое слово
await fetch('/api/config/keywords', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    keyword: 'технологии',
    category: 'technology',
    priority: 10
  })
});
```

## 🔧 Настройка

1. **Миграция выполнится автоматически** при первом запуске
2. **Добавьте источники** через API
3. **Добавьте ключевые слова** через API
4. **Активируйте workflow** в n8n

## 📚 Подробнее

См. [docs/CONFIGURATION_GUIDE.md](CONFIGURATION_GUIDE.md) для:
- Полное описание API
- Примеры для разных языков
- Настройка расписания
- Персональные настройки пользователей
