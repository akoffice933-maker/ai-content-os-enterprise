# 🌐 Интеграция с веб-сайтом

Руководство по публикации новостей на ваш веб-сайт.

## 📋 Варианты интеграции

### Вариант 1: REST API (рекомендуется)

Система предоставляет REST API для получения новостей.

**Endpoints:**

- `GET /api/news` - список новостей
- `GET /api/news/{id}` - конкретная новость
- `GET /api/news/rss` - RSS feed
- `GET /api/news/categories` - список категорий

### Вариант 2: RSS Feed

Автоматически генерируемый RSS feed для интеграции с любым CMS.

### Вариант 3: Webhook публикация

Автоматическая публикация через webhook на ваш сайт.

---

## 🚀 Вариант 1: REST API

### Запуск News API сервера

API сервер уже включен в `docker-compose.yml` и запускается автоматически.

### Примеры использования

#### JavaScript (Frontend)

```javascript
// Получить список новостей
async function getNews(limit = 20, offset = 0) {
  const response = await fetch(`https://your-domain.com/api/news?limit=${limit}&offset=${offset}`);
  const data = await response.json();
  return data;
}

// Получить конкретную новость
async function getNewsItem(id) {
  const response = await fetch(`https://your-domain.com/api/news/${id}`);
  return await response.json();
}

// Получить RSS feed
async function getRSSFeed() {
  const response = await fetch(`https://your-domain.com/api/news/rss`);
  return await response.text(); // XML
}
```

#### PHP (WordPress, Drupal)

```php
<?php
// Получить новости
$response = file_get_contents('https://your-domain.com/api/news?limit=10');
$news = json_decode($response, true);

foreach ($news['data'] as $item) {
    echo "<h2>{$item['title']}</h2>";
    echo "<p>{$item['summary']}</p>";
    echo "<a href='{$item['url']}'>Читать далее</a>";
}
?>
```

#### Python (Django, Flask)

```python
import requests

def get_news(limit=20, offset=0):
    response = requests.get(
        'https://your-domain.com/api/news',
        params={'limit': limit, 'offset': offset}
    )
    return response.json()

# Использование
news = get_news(limit=10)
for item in news['data']:
    print(f"{item['title']}: {item['summary']}")
```

#### React компонент

```jsx
import React, { useEffect, useState } from 'react';

function NewsList() {
  const [news, setNews] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetch('https://your-domain.com/api/news?limit=10')
      .then(res => res.json())
      .then(data => {
        setNews(data.data);
        setLoading(false);
      });
  }, []);

  if (loading) return <div>Загрузка...</div>;

  return (
    <div>
      {news.map(item => (
        <article key={item.id}>
          <h2>{item.title}</h2>
          <p>{item.summary}</p>
          <a href={item.url}>Источник</a>
          <time>{new Date(item.published_at).toLocaleDateString()}</time>
        </article>
      ))}
    </div>
  );
}
```

---

## 📡 Вариант 2: RSS Feed

### Использование RSS

RSS feed доступен по адресу: `https://your-domain.com/api/news/rss`

### Интеграция с WordPress

1. Установите плагин "RSS Aggregator" или используйте встроенный импорт
2. Добавьте URL: `https://your-domain.com/api/news/rss`
3. Настройте автоматическое обновление

### Интеграция с другими CMS

- **Drupal**: Модуль "Aggregator"
- **Joomla**: Расширение "RSS Feed"
- **Custom**: Парсите XML стандартным способом

### Пример парсинга RSS (JavaScript)

```javascript
async function parseRSS() {
  const response = await fetch('https://your-domain.com/api/news/rss');
  const xml = await response.text();
  
  const parser = new DOMParser();
  const doc = parser.parseFromString(xml, 'text/xml');
  
  const items = doc.querySelectorAll('item');
  items.forEach(item => {
    const title = item.querySelector('title').textContent;
    const link = item.querySelector('link').textContent;
    const description = item.querySelector('description').textContent;
    
    console.log({ title, link, description });
  });
}
```

---

## 🔗 Вариант 3: Автоматическая публикация через Webhook

### Настройка workflow

1. Импортируйте `workflows/03_publish_to_website.json` в n8n
2. Настройте переменные окружения:
   ```bash
   WEBSITE_API_URL=https://your-website.com
   WEBSITE_API_KEY=your-api-key
   ```
3. Активируйте workflow

### Формат данных для публикации

```json
{
  "title": "Заголовок новости",
  "content": "Полный текст новости",
  "source": "Источник",
  "source_url": "https://original-article-url.com",
  "category": "technology"
}
```

---

## 🎨 Примеры интеграции

### WordPress Shortcode

Создайте файл `news-shortcode.php`:

```php
<?php
function ai_content_news_shortcode($atts) {
    $limit = isset($atts['limit']) ? $atts['limit'] : 5;
    $category = isset($atts['category']) ? $atts['category'] : null;
    
    $url = "https://your-domain.com/api/news?limit={$limit}";
    if ($category) {
        $url .= "&category={$category}";
    }
    
    $response = wp_remote_get($url);
    $data = json_decode(wp_remote_retrieve_body($response), true);
    
    $output = '<div class="ai-content-news">';
    foreach ($data['data'] as $item) {
        $output .= '<article>';
        $output .= '<h3>' . esc_html($item['title']) . '</h3>';
        $output .= '<p>' . esc_html($item['summary']) . '</p>';
        $output .= '<a href="' . esc_url($item['url']) . '">Читать далее</a>';
        $output .= '</article>';
    }
    $output .= '</div>';
    
    return $output;
}
add_shortcode('ai_news', 'ai_content_news_shortcode');
```

Использование: `[ai_news limit="10" category="technology"]`

---

### React компонент с автообновлением

```jsx
import React, { useEffect, useState } from 'react';

function LiveNewsFeed() {
  const [news, setNews] = useState([]);

  useEffect(() => {
    const fetchNews = async () => {
      const response = await fetch('https://your-domain.com/api/news?limit=5');
      const data = await response.json();
      setNews(data.data);
    };

    fetchNews();
    const interval = setInterval(fetchNews, 60000); // Обновление каждую минуту

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="news-feed">
      <h2>Последние новости</h2>
      {news.map(item => (
        <div key={item.id} className="news-item">
          <h3>{item.title}</h3>
          <p>{item.summary}</p>
          <span className="source">{item.source}</span>
          <time>{new Date(item.published_at).toLocaleString()}</time>
        </div>
      ))}
    </div>
  );
}
```

---

### Vue.js компонент

```vue
<template>
  <div class="news-list">
    <article v-for="item in news" :key="item.id" class="news-item">
      <h2>{{ item.title }}</h2>
      <p>{{ item.summary }}</p>
      <a :href="item.url" target="_blank">Источник</a>
      <time>{{ formatDate(item.published_at) }}</time>
    </article>
  </div>
</template>

<script>
export default {
  data() {
    return {
      news: []
    };
  },
  mounted() {
    this.fetchNews();
  },
  methods: {
    async fetchNews() {
      const response = await fetch('https://your-domain.com/api/news?limit=10');
      const data = await response.json();
      this.news = data.data;
    },
    formatDate(date) {
      return new Date(date).toLocaleDateString('ru-RU');
    }
  }
};
</script>
```

---

## 🔐 Безопасность API

### CORS настройки

API сервер настроен с CORS для работы с веб-сайтами. Для production рекомендуется ограничить домены:

```python
# В news_api.py
CORS(app, resources={
    r"/api/*": {
        "origins": ["https://your-website.com"],
        "methods": ["GET"],
        "allow_headers": ["Content-Type"]
    }
})
```

### Rate Limiting

Nginx уже настроен с rate limiting. Дополнительно можно добавить в API:

```python
from flask_limiter import Limiter

limiter = Limiter(
    app,
    key_func=lambda: request.remote_addr,
    default_limits=["100 per hour"]
)

@app.route('/api/news')
@limiter.limit("50 per minute")
def get_news():
    # ...
```

---

## 📊 Мониторинг публикаций

### Проверка статистики

```sql
-- Количество опубликованных новостей
SELECT COUNT(*) FROM pending_news WHERE published_at IS NOT NULL;

-- Новости по категориям
SELECT category, COUNT(*) 
FROM pending_news 
WHERE published_at IS NOT NULL 
GROUP BY category;

-- Самые популярные новости
SELECT title, views 
FROM pending_news 
WHERE published_at IS NOT NULL 
ORDER BY views DESC 
LIMIT 10;
```

---

## 🎯 Автоматическая публикация

### Настройка workflow для автоматической публикации

1. **Импортируйте** `workflows/03_publish_to_website.json` в n8n
2. **Настройте расписание** (например, каждые 30 минут)
3. **Укажите API endpoint** вашего сайта в `.env`:
   ```bash
   WEBSITE_API_URL=https://your-website.com/api
   WEBSITE_API_KEY=your-secret-key
   ```
4. **Активируйте workflow**

### Workflow будет:
- Получать утвержденные новости
- Публиковать их на ваш сайт через API
- Обновлять статус `published_at` в БД
- Логировать результаты

---

## 🔄 Обновление RSS Feed

### Автоматическое обновление

Workflow `04_generate_rss_feed.json` автоматически:
- Генерирует RSS feed из опубликованных новостей
- Сохраняет файл локально
- Загружает на ваш сайт (если настроен webhook)

### Ручное обновление

```bash
# Запуск workflow через n8n API
curl -X POST https://your-domain.com/webhook/generate-rss \
  -H "Content-Type: application/json"
```

---

## 📝 Примеры конфигурации для популярных CMS

### WordPress

**Через REST API:**
```php
// functions.php
function fetch_ai_news() {
    $response = wp_remote_get('https://your-domain.com/api/news?limit=5');
    $news = json_decode(wp_remote_retrieve_body($response), true);
    
    foreach ($news['data'] as $item) {
        // Создать пост WordPress
        wp_insert_post([
            'post_title' => $item['title'],
            'post_content' => $item['summary'],
            'post_status' => 'publish',
            'post_type' => 'post'
        ]);
    }
}
```

### Drupal

```php
// Модуль для импорта новостей
function ai_content_import_news() {
    $response = \Drupal::httpClient()->get('https://your-domain.com/api/news');
    $news = json_decode($response->getBody(), true);
    
    foreach ($news['data'] as $item) {
        $node = \Drupal\node\Entity\Node::create([
            'type' => 'article',
            'title' => $item['title'],
            'body' => $item['summary'],
        ]);
        $node->save();
    }
}
```

---

## 🚀 Быстрый старт

1. **Запустите систему:**
   ```bash
   docker compose up -d
   ```

2. **Проверьте API:**
   ```bash
   curl http://localhost/api/news
   ```

3. **Интегрируйте на сайт:**
   - Используйте примеры кода выше
   - Или подключите RSS feed

4. **Настройте автоматическую публикацию:**
   - Импортируйте workflow `03_publish_to_website.json`
   - Настройте переменные окружения
   - Активируйте workflow

---

## 📞 Поддержка

При проблемах с интеграцией:
1. Проверьте доступность API: `curl http://localhost/api/news`
2. Проверьте логи: `docker compose logs news-api`
3. Проверьте CORS настройки
4. Убедитесь, что новости опубликованы (`published_at IS NOT NULL`)

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
