# ⚙️ Руководство по настройке источников новостей

Как настроить, какой контент искать и откуда получать новости.

## 🎯 Обзор

Система позволяет настраивать:
1. **Источники новостей** - откуда получать новости (RSS, API, webhooks)
2. **Ключевые слова** - что искать в новостях
3. **Поисковые запросы** - сохраненные комбинации источников и ключевых слов
4. **Персональные настройки** - предпочтения пользователей

---

## 📋 Управление источниками новостей

### Получить список источников

```bash
GET /api/config/sources
```

**Параметры:**
- `active_only=true` - только активные источники

**Ответ:**
```json
[
  {
    "id": 1,
    "name": "News API",
    "source_type": "api",
    "source_url": "https://newsapi.org/v2/everything",
    "api_key": "***",
    "is_active": true,
    "priority": 10,
    "update_interval": 3600,
    "last_fetched_at": "2024-01-15T10:00:00Z",
    "fetch_count": 150
  }
]
```

### Добавить новый источник

```bash
POST /api/config/sources
Content-Type: application/json

{
  "name": "TechCrunch RSS",
  "source_type": "rss",
  "source_url": "https://techcrunch.com/feed/",
  "is_active": true,
  "priority": 8,
  "update_interval": 1800
}
```

**Типы источников:**
- `api` - REST API (News API, etc.)
- `rss` - RSS/Atom feed
- `webhook` - Webhook для получения новостей
- `scraper` - Веб-скрапинг (требует дополнительной настройки)

### Обновить источник

```bash
PUT /api/config/sources/{id}
Content-Type: application/json

{
  "is_active": false,
  "priority": 5
}
```

### Удалить источник

```bash
DELETE /api/config/sources/{id}
```

---

## 🔍 Управление ключевыми словами

### Получить список ключевых слов

```bash
GET /api/config/keywords
```

**Параметры:**
- `active_only=true` - только активные
- `category=technology` - фильтр по категории

**Ответ:**
```json
[
  {
    "id": 1,
    "keyword": "искусственный интеллект",
    "category": "technology",
    "language": "ru",
    "is_active": true,
    "priority": 10,
    "match_type": "contains"
  }
]
```

### Добавить ключевое слово

```bash
POST /api/config/keywords
Content-Type: application/json

{
  "keyword": "машинное обучение",
  "category": "technology",
  "language": "ru",
  "priority": 9,
  "match_type": "contains"
}
```

**Типы совпадений:**
- `contains` - содержит ключевое слово (по умолчанию)
- `exact` - точное совпадение
- `regex` - регулярное выражение

### Удалить ключевое слово

```bash
DELETE /api/config/keywords/{id}
```

---

## 🔎 Поисковые запросы

### Создать поисковый запрос

```bash
POST /api/config/queries
Content-Type: application/json

{
  "name": "AI и технологии",
  "description": "Новости об AI и технологиях",
  "query_type": "keywords",
  "keywords": [1, 2, 3],
  "categories": ["technology", "science"],
  "sources": [1, 2],
  "language": "ru",
  "min_relevance": 5,
  "is_active": true,
  "schedule_cron": "0 */2 * * *"
}
```

**Типы запросов:**
- `keywords` - по ключевым словам
- `category` - по категориям
- `source` - из конкретных источников
- `custom` - кастомный запрос

**Cron расписание:**
- `0 */2 * * *` - каждые 2 часа
- `0 9 * * *` - каждый день в 9:00
- `0 9 * * 1` - каждый понедельник в 9:00

---

## 👤 Персональные настройки пользователей

### Получить настройки пользователя

```bash
GET /api/config/users/{user_id}/preferences
```

### Обновить настройки

```bash
PUT /api/config/users/{user_id}/preferences
Content-Type: application/json

{
  "preferred_categories": ["technology", "science"],
  "preferred_keywords": ["AI", "машинное обучение"],
  "excluded_keywords": ["реклама", "спам"],
  "preferred_sources": [1, 2, 3],
  "min_relevance_score": 7,
  "notification_enabled": true,
  "digest_frequency": "daily"
}
```

**Частота дайджестов:**
- `hourly` - каждый час
- `daily` - ежедневно
- `weekly` - еженедельно

---

## 🚀 Примеры использования

### JavaScript

```javascript
// Получить активные источники
async function getSources() {
  const response = await fetch('/api/config/sources?active_only=true');
  return await response.json();
}

// Добавить источник
async function addSource(sourceData) {
  const response = await fetch('/api/config/sources', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(sourceData)
  });
  return await response.json();
}

// Добавить ключевое слово
async function addKeyword(keyword) {
  const response = await fetch('/api/config/keywords', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      keyword: keyword,
      category: 'technology',
      priority: 10
    })
  });
  return await response.json();
}
```

### Python

```python
import requests

# Получить источники
def get_sources():
    response = requests.get('http://localhost/api/config/sources?active_only=true')
    return response.json()

# Добавить источник
def add_source(name, url, source_type='rss'):
    response = requests.post('http://localhost/api/config/sources', json={
        'name': name,
        'source_type': source_type,
        'source_url': url,
        'is_active': True,
        'priority': 5
    })
    return response.json()

# Добавить ключевое слово
def add_keyword(keyword, category='news'):
    response = requests.post('http://localhost/api/config/keywords', json={
        'keyword': keyword,
        'category': category,
        'priority': 10
    })
    return response.json()
```

### cURL

```bash
# Получить источники
curl http://localhost/api/config/sources

# Добавить RSS источник
curl -X POST http://localhost/api/config/sources \
  -H "Content-Type: application/json" \
  -d '{
    "name": "BBC News",
    "source_type": "rss",
    "source_url": "http://feeds.bbci.co.uk/news/rss.xml",
    "is_active": true,
    "priority": 10
  }'

# Добавить ключевое слово
curl -X POST http://localhost/api/config/keywords \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "кибербезопасность",
    "category": "technology",
    "priority": 9
  }'
```

---

## 📝 Настройка через n8n

### Импорт workflow

1. Импортируйте `workflows/01_news_collection_configured.json` в n8n
2. Workflow автоматически:
   - Получает активные источники из БД
   - Получает ключевые слова из БД
   - Комбинирует их для поиска
   - Фильтрует результаты по ключевым словам
   - Сохраняет в БД

### Ручной запуск поиска

Создайте webhook workflow:

```json
{
  "webhook": "/webhook/search-news",
  "action": "Get sources and keywords from DB",
  "action": "Search news",
  "action": "Save to DB"
}
```

---

## 🎨 Веб-интерфейс (опционально)

Можно создать простой веб-интерфейс для управления:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Настройка источников новостей</title>
</head>
<body>
    <h1>Источники новостей</h1>
    
    <form id="sourceForm">
        <input type="text" id="sourceName" placeholder="Название" required>
        <select id="sourceType" required>
            <option value="rss">RSS Feed</option>
            <option value="api">API</option>
        </select>
        <input type="url" id="sourceUrl" placeholder="URL" required>
        <button type="submit">Добавить</button>
    </form>
    
    <h2>Ключевые слова</h2>
    <form id="keywordForm">
        <input type="text" id="keyword" placeholder="Ключевое слово" required>
        <input type="text" id="category" placeholder="Категория">
        <button type="submit">Добавить</button>
    </form>
    
    <script>
        // Добавить источник
        document.getElementById('sourceForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                name: document.getElementById('sourceName').value,
                source_type: document.getElementById('sourceType').value,
                source_url: document.getElementById('sourceUrl').value,
                is_active: true
            };
            
            await fetch('/api/config/sources', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            
            alert('Источник добавлен!');
        });
        
        // Добавить ключевое слово
        document.getElementById('keywordForm').addEventListener('submit', async (e) => {
            e.preventDefault();
            const data = {
                keyword: document.getElementById('keyword').value,
                category: document.getElementById('category').value || 'news',
                priority: 10
            };
            
            await fetch('/api/config/keywords', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(data)
            });
            
            alert('Ключевое слово добавлено!');
        });
    </script>
</body>
</html>
```

---

## 🔄 Автоматическое обновление

### Настройка расписания

Workflow `01_news_collection_configured.json` автоматически:
1. Запускается по расписанию (каждый час)
2. Получает активные источники
3. Получает ключевые слова
4. Ищет новости по всем комбинациям
5. Сохраняет результаты в БД

### Ручной запуск

```bash
# Через n8n API
curl -X POST http://localhost/webhook/search-news

# Или через workflow execution
curl -X POST http://localhost/api/v1/workflows/{workflow_id}/execute
```

---

## 📊 Мониторинг

### Статистика источников

```sql
-- Самые активные источники
SELECT name, fetch_count, last_fetched_at
FROM news_sources
WHERE is_active = TRUE
ORDER BY fetch_count DESC;

-- Источники с ошибками
SELECT name, error_count, last_error
FROM news_sources
WHERE error_count > 0
ORDER BY error_count DESC;
```

### Статистика ключевых слов

```sql
-- Самые используемые ключевые слова
SELECT keyword, COUNT(*) as usage_count
FROM search_keywords sk
JOIN pending_news pn ON pn.category = sk.category
GROUP BY keyword
ORDER BY usage_count DESC;
```

---

## 🛠️ Troubleshooting

### Источник не работает

1. Проверьте URL и доступность
2. Проверьте API ключ (если требуется)
3. Проверьте логи:
   ```bash
   docker compose logs n8n | grep "Fetch"
   ```

### Новости не находятся

1. Проверьте активность ключевых слов
2. Проверьте тип совпадения (`contains` vs `exact`)
3. Проверьте язык ключевых слов

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
