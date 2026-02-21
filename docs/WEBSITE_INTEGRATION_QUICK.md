# 🌐 Быстрая интеграция с сайтом

## ✅ Что добавлено

1. **News API сервер** - REST API для получения новостей
2. **RSS Feed** - автоматически генерируемый RSS
3. **Workflow публикации** - автоматическая публикация на сайт
4. **Примеры кода** - для WordPress, React, Vue.js, PHP

## 🚀 3 способа получить новости на сайт

### Способ 1: REST API (самый гибкий)

```javascript
// Простой пример
fetch('https://your-domain.com/api/news?limit=10')
  .then(res => res.json())
  .then(data => {
    data.data.forEach(news => {
      console.log(news.title, news.summary);
    });
  });
```

**Endpoints:**
- `GET /api/news` - список новостей
- `GET /api/news/{id}` - конкретная новость
- `GET /api/news/rss` - RSS feed
- `GET /api/news/categories` - категории

### Способ 2: RSS Feed (для CMS)

Просто подключите RSS feed в вашем CMS:
```
https://your-domain.com/api/news/rss
```

### Способ 3: Автоматическая публикация

Workflow автоматически публикует новости на ваш сайт через webhook.

## 📝 Минимальный пример для сайта

### HTML + JavaScript

```html
<!DOCTYPE html>
<html>
<head>
    <title>Новости</title>
</head>
<body>
    <div id="news-container"></div>
    
    <script>
        fetch('https://your-domain.com/api/news?limit=5')
            .then(res => res.json())
            .then(data => {
                const container = document.getElementById('news-container');
                data.data.forEach(news => {
                    const article = document.createElement('article');
                    article.innerHTML = `
                        <h2>${news.title}</h2>
                        <p>${news.summary}</p>
                        <a href="${news.url}">Источник</a>
                    `;
                    container.appendChild(article);
                });
            });
    </script>
</body>
</html>
```

## 🔧 Настройка

1. **Запустите систему:**
   ```bash
   docker compose up -d
   ```

2. **Проверьте API:**
   ```bash
   curl http://localhost/api/news
   ```

3. **Интегрируйте на сайт:**
   - Используйте примеры из `docs/WEBSITE_INTEGRATION.md`
   - Или подключите RSS feed

## 📚 Подробнее

См. [docs/WEBSITE_INTEGRATION.md](WEBSITE_INTEGRATION.md) для:
- Примеры для WordPress, Drupal, React, Vue.js
- Настройка автоматической публикации
- Безопасность и rate limiting
- Мониторинг публикаций
