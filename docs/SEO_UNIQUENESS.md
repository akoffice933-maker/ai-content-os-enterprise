# 🔍 SEO и Уникальность контента

Система автоматической проверки уникальности статей и SEO-анализа для продвижения.

## 🎯 Возможности

1. **Проверка уникальности** - автоматическое сравнение с существующим контентом
2. **SEO-анализ** - метрики для оптимизации под поисковые системы
3. **Обнаружение дубликатов** - поиск похожего контента
4. **AI-уникализация** - автоматическое переписывание контента через GPT-4
5. **Рекомендации** - советы по улучшению SEO

---

## 📊 Метрики уникальности

### Uniqueness Score (0-100%)

- **90-100%** - отличная уникальность ✅
- **70-89%** - хорошая уникальность ⚠️
- **50-69%** - низкая уникальность ❌
- **<50%** - критически низкая уникальность 🚨

### Метод проверки

Система использует алгоритм на основе:
- Jaccard similarity (сравнение множеств слов)
- Сравнение с последними 100 статьями
- Анализ структуры текста

---

## 📈 SEO метрики

### Основные показатели

1. **Word Count** - количество слов
   - Оптимально: 300-1000 слов
   - Минимум: 300 слов для SEO

2. **Keyword Density** - плотность ключевых слов
   - Автоматический расчет топ-10 слов
   - Поддержка фразовых ключевых слов

3. **Readability Score** - читаемость текста
   - Упрощенная формула Flesch Reading Ease
   - Оптимально: 60+ баллов

4. **Title Length** - длина заголовка
   - Оптимально: 50-60 символов
   - Для SEO важно уместить в поисковой выдаче

5. **Description Length** - длина описания
   - Оптимально: 120-160 символов
   - Для meta description

6. **H1/H2 Count** - количество заголовков
   - H1 должен быть один
   - H2 для структурирования

7. **Image Count** - количество изображений
   - Рекомендуется минимум 1 изображение

8. **Overall SEO Score** - общий SEO балл (0-100)

---

## 🚀 API Endpoints

### Проверить SEO и уникальность

```bash
POST /api/seo/check/{news_id}
```

**Ответ:**
```json
{
  "news_id": 123,
  "uniqueness_score": 85.5,
  "seo_metrics": {
    "word_count": 450,
    "character_count": 2850,
    "keyword_density": {
      "технологии": 2.5,
      "искусственный интеллект": 1.8
    },
    "readability_score": 65.2,
    "meta_title_length": 58,
    "meta_description_length": 145,
    "h1_count": 1,
    "h2_count": 3,
    "image_count": 2,
    "seo_score": 78.5
  },
  "recommendations": [
    {
      "type": "info",
      "message": "Добавьте больше ключевых слов для улучшения SEO."
    }
  ]
}
```

### Получить метрики статьи

```bash
GET /api/seo/news/{news_id}
```

**Ответ:**
```json
{
  "uniqueness": {
    "id": 1,
    "news_id": 123,
    "uniqueness_score": 85.5,
    "checked_at": "2024-01-15T10:30:00Z"
  },
  "seo": {
    "id": 1,
    "news_id": 123,
    "word_count": 450,
    "seo_score": 78.5,
    "checked_at": "2024-01-15T10:30:00Z"
  }
}
```

### Проверить дубликаты

```bash
GET /api/seo/duplicates/{news_id}
```

**Ответ:**
```json
{
  "news_id": 123,
  "duplicates": [
    {
      "id": 124,
      "title": "Похожая статья",
      "url": "https://example.com/news/124",
      "similarity": 45.2
    }
  ]
}
```

---

## 🤖 Автоматическая уникализация

### Workflow для переписывания

Workflow `06_seo_uniqueness_check.json` автоматически:

1. Проверяет уникальность новых статей
2. Если уникальность < 70%:
   - Переписывает контент через GPT-4
   - Сохраняет оригинал и переписанную версию
   - Логирует использование API
   - Повторно проверяет уникальность

### Настройка workflow

1. Импортируйте `workflows/06_seo_uniqueness_check.json` в n8n
2. Настройте OpenAI credentials
3. Активируйте workflow

### Стоимость

- GPT-4 для переписывания: ~$0.03-0.05 за статью
- Автоматически отслеживается в `ai_api_usage`

---

## 📝 Примеры использования

### JavaScript

```javascript
// Проверить SEO и уникальность
async function checkSEO(newsId) {
  const response = await fetch(`/api/seo/check/${newsId}`, {
    method: 'POST'
  });
  return await response.json();
}

// Получить метрики
async function getMetrics(newsId) {
  const response = await fetch(`/api/seo/news/${newsId}`);
  return await response.json();
}

// Проверить дубликаты
async function checkDuplicates(newsId) {
  const response = await fetch(`/api/seo/duplicates/${newsId}`);
  return await response.json();
}
```

### Python

```python
import requests

def check_seo(news_id):
    response = requests.post(f'http://localhost/api/seo/check/{news_id}')
    return response.json()

def get_metrics(news_id):
    response = requests.get(f'http://localhost/api/seo/news/{news_id}')
    return response.json()
```

### cURL

```bash
# Проверить SEO
curl -X POST http://localhost/api/seo/check/123

# Получить метрики
curl http://localhost/api/seo/news/123

# Проверить дубликаты
curl http://localhost/api/seo/duplicates/123
```

---

## 📊 Мониторинг

### Статистика уникальности

```sql
-- Средняя уникальность
SELECT AVG(uniqueness_score) as avg_uniqueness
FROM content_uniqueness;

-- Статьи с низкой уникальностью
SELECT n.id, n.title, cu.uniqueness_score
FROM pending_news n
JOIN content_uniqueness cu ON n.id = cu.news_id
WHERE cu.uniqueness_score < 70
ORDER BY cu.uniqueness_score ASC;

-- Статистика переписываний
SELECT COUNT(*) as total_rewrites,
       AVG(uniqueness_after - uniqueness_before) as avg_improvement
FROM content_rewrites;
```

### SEO статистика

```sql
-- Средний SEO score
SELECT AVG(seo_score) as avg_seo_score
FROM seo_metrics;

-- Топ статей по SEO
SELECT n.id, n.title, sm.seo_score
FROM pending_news n
JOIN seo_metrics sm ON n.id = sm.news_id
ORDER BY sm.seo_score DESC
LIMIT 10;
```

---

## 🎯 Рекомендации по улучшению

### Низкая уникальность

1. **Автоматическое переписывание** - используйте workflow
2. **Ручное редактирование** - перефразирование ключевых фраз
3. **Добавление уникального контента** - собственные выводы, анализ

### Низкий SEO score

1. **Увеличить количество слов** - минимум 300 слов
2. **Оптимизировать заголовок** - 50-60 символов
3. **Добавить изображения** - минимум 1 изображение
4. **Улучшить читаемость** - упростить предложения
5. **Добавить ключевые слова** - естественное вхождение

---

## 🔄 Автоматическая проверка

### Настройка расписания

Workflow автоматически проверяет:
- Новые статьи каждые 30 минут
- Только одобренные статьи
- Автоматически переписывает при низкой уникальности

### Ручной запуск

```bash
# Через API
curl -X POST http://localhost/api/seo/check/123

# Через n8n webhook
curl -X POST http://localhost/webhook/check-seo \
  -H "Content-Type: application/json" \
  -d '{"news_id": 123}'
```

---

## 🛠️ Интеграция с внешними сервисами

### Copyscape API (опционально)

Можно расширить для интеграции с:
- Copyscape API
- Plagiarism API
- Duplicate Content Checker

### Пример расширения

```python
def check_with_copyscape(text):
    # Интеграция с Copyscape API
    # Возвращает более точные результаты
    pass
```

---

## 📚 База данных

### Таблицы

1. **content_uniqueness** - метрики уникальности
2. **seo_metrics** - SEO метрики
3. **content_rewrites** - история переписываний
4. **duplicate_content** - обнаруженные дубликаты
5. **seo_keywords** - отслеживание ключевых слов

---

## 🚨 Troubleshooting

### Низкая точность проверки

1. Увеличьте количество сравниваемых статей
2. Используйте внешние API (Copyscape)
3. Настройте пороги срабатывания

### Workflow не переписывает

1. Проверьте OpenAI API ключ
2. Проверьте порог уникальности (по умолчанию 70%)
3. Проверьте логи n8n

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
