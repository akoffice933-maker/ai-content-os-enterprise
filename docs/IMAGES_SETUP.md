# 📸 Работа с изображениями для новостей

Руководство по добавлению, генерации и управлению изображениями для новостного контента.

## 🎯 Возможности

1. **Загрузка изображений** - ручная загрузка через API
2. **AI генерация** - автоматическое создание изображений через DALL-E
3. **Оптимизация** - автоматическое сжатие и изменение размера
4. **Метаданные** - хранение информации об изображениях в БД

---

## 📋 Структура БД

### Таблица `news_images`

Хранит метаданные всех изображений:

- `id` - уникальный ID
- `news_id` - связь с новостью
- `image_url` - публичный URL изображения
- `image_path` - путь к файлу на сервере
- `image_type` - формат (jpg, png, webp)
- `image_size` - размер в байтах
- `width`, `height` - размеры изображения
- `alt_text` - альтернативный текст
- `source` - источник: `manual`, `ai_generated`, `external`, `scraped`
- `generated_by` - модель AI (если сгенерировано)
- `generation_prompt` - промпт для генерации

### Поля в `pending_news`

- `image_url` - основное изображение новости
- `image_path` - локальный путь
- `image_generated` - флаг AI генерации
- `image_source` - источник изображения

---

## 🚀 API Endpoints

### 1. Загрузка изображения

```bash
POST /api/news/{news_id}/image
Content-Type: multipart/form-data

# Form data:
image: [файл изображения]
```

**Пример:**

```bash
curl -X POST https://your-domain.com/api/news/123/image \
  -F "image=@/path/to/image.jpg"
```

**Ответ:**

```json
{
  "id": 1,
  "url": "https://your-domain.com/api/images/123_abc123.jpg",
  "width": 1920,
  "height": 1080,
  "size": 245678
}
```

### 2. Получить все изображения новости

```bash
GET /api/news/{news_id}/images
```

**Ответ:**

```json
[
  {
    "id": 1,
    "image_url": "https://your-domain.com/api/images/123_abc123.jpg",
    "image_type": "jpg",
    "width": 1920,
    "height": 1080,
    "alt_text": null,
    "source": "manual",
    "created_at": "2024-01-15T10:30:00Z"
  }
]
```

### 3. Получить изображение

```bash
GET /api/images/{filename}
```

Прямой доступ к файлу изображения.

### 4. Запросить генерацию через AI

```bash
POST /api/news/{news_id}/generate-image
```

**Ответ:**

```json
{
  "message": "Image generation requested",
  "news_id": 123,
  "prompt_suggestion": "Заголовок новости. Краткое описание..."
}
```

Этот endpoint триггерит n8n workflow для генерации изображения через DALL-E.

---

## 🤖 AI Генерация изображений

### Настройка workflow

1. **Импортируйте** `workflows/05_generate_news_image.json` в n8n
2. **Настройте** OpenAI credentials в n8n
3. **Активируйте** workflow

### Как это работает

1. Запрос на `/api/news/{id}/generate-image`
2. Workflow получает новость из БД
3. Формирует промпт: `"{title}. {summary}. Professional news illustration"`
4. Генерирует изображение через DALL-E 3
5. Скачивает изображение
6. Оптимизирует и сохраняет
7. Обновляет БД с URL изображения
8. Логирует использование API

### Стоимость

- **DALL-E 3 Standard (1024x1024)**: ~$0.04 за изображение
- **DALL-E 3 HD (1024x1024)**: ~$0.08 за изображение

Стоимость автоматически отслеживается в `ai_api_usage` и `ai_cost_daily`.

---

## 📝 Примеры использования

### JavaScript (Frontend)

```javascript
// Загрузка изображения
async function uploadNewsImage(newsId, imageFile) {
  const formData = new FormData();
  formData.append('image', imageFile);
  
  const response = await fetch(`https://your-domain.com/api/news/${newsId}/image`, {
    method: 'POST',
    body: formData
  });
  
  return await response.json();
}

// Генерация через AI
async function generateNewsImage(newsId) {
  const response = await fetch(`https://your-domain.com/api/news/${newsId}/generate-image`, {
    method: 'POST'
  });
  
  return await response.json();
}

// Получение изображений
async function getNewsImages(newsId) {
  const response = await fetch(`https://your-domain.com/api/news/${newsId}/images`);
  return await response.json();
}
```

### Python

```python
import requests

def upload_news_image(news_id, image_path):
    url = f"https://your-domain.com/api/news/{news_id}/image"
    
    with open(image_path, 'rb') as f:
        files = {'image': f}
        response = requests.post(url, files=files)
    
    return response.json()

def generate_ai_image(news_id):
    url = f"https://your-domain.com/api/news/{news_id}/generate-image"
    response = requests.post(url)
    return response.json()
```

### HTML форма

```html
<form id="imageUploadForm">
  <input type="file" id="imageInput" accept="image/*" required>
  <button type="submit">Загрузить изображение</button>
</form>

<script>
document.getElementById('imageUploadForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  
  const formData = new FormData();
  formData.append('image', document.getElementById('imageInput').files[0]);
  
  const newsId = 123; // ID новости
  const response = await fetch(`/api/news/${newsId}/image`, {
    method: 'POST',
    body: formData
  });
  
  const result = await response.json();
  console.log('Image uploaded:', result);
});
</script>
```

---

## 🎨 Автоматическая оптимизация

Все загруженные изображения автоматически:

1. **Конвертируются в RGB** (если необходимо)
2. **Изменяют размер** до максимум 1920px по ширине
3. **Сжимаются** с качеством 85% для JPEG
4. **Оптимизируются** для веб-использования

**Поддерживаемые форматы:**
- JPEG/JPG
- PNG
- GIF
- WebP

**Максимальный размер файла:** 10MB

---

## 🔄 Workflow для автоматической генерации

### Сценарий: Автоматическая генерация для новых новостей

1. Создайте workflow в n8n:
   - **Trigger**: Schedule (каждые 30 минут)
   - **Action**: Получить новости без изображений
   - **Action**: Для каждой новости → Generate Image

2. **SQL запрос для получения новостей без изображений:**

```sql
SELECT id, title, summary 
FROM pending_news 
WHERE published_at IS NOT NULL 
  AND image_url IS NULL 
  AND is_approved = true
ORDER BY published_at DESC
LIMIT 10
```

3. **Для каждой новости:**
   - Вызвать `/api/news/{id}/generate-image`
   - Или напрямую использовать DALL-E node в n8n

---

## 📊 Мониторинг использования

### Статистика изображений

```sql
-- Количество изображений по источникам
SELECT source, COUNT(*) as count
FROM news_images
GROUP BY source;

-- Средний размер изображений
SELECT AVG(image_size) as avg_size, 
       AVG(width) as avg_width, 
       AVG(height) as avg_height
FROM news_images;

-- Стоимость AI генерации
SELECT COUNT(*) as total_generated,
       SUM(cost_usd) as total_cost
FROM ai_api_usage
WHERE model LIKE 'dall-e%';
```

---

## 🔐 Безопасность

1. **Валидация файлов:**
   - Проверка расширения
   - Проверка MIME типа
   - Ограничение размера (10MB)

2. **Хранение:**
   - Изображения хранятся в Docker volume
   - Не доступны напрямую извне
   - Только через API

3. **Rate Limiting:**
   - Nginx ограничивает количество запросов
   - Защита от злоупотреблений

---

## 🛠️ Troubleshooting

### Проблема: Изображение не загружается

```bash
# Проверьте логи
docker compose logs news-api

# Проверьте права доступа
docker compose exec news-api ls -la /app/uploads/images

# Проверьте размер volume
docker volume inspect aicontentos_news_images
```

### Проблема: AI генерация не работает

1. Проверьте OpenAI API ключ в n8n
2. Проверьте workflow активацию
3. Проверьте логи n8n:
   ```bash
   docker compose logs n8n | grep "generate-news-image"
   ```

### Проблема: Изображения не отображаются

1. Проверьте Nginx конфигурацию
2. Проверьте URL изображения в БД
3. Проверьте доступность через:
   ```bash
   curl http://localhost/api/images/filename.jpg
   ```

---

## 📚 Дополнительные возможности

### Интеграция с внешними сервисами

Можно расширить для работы с:
- **AWS S3** - облачное хранилище
- **Cloudinary** - CDN и обработка изображений
- **Imgur API** - публичное хранилище
- **Stable Diffusion** - альтернатива DALL-E

### Batch обработка

Создайте workflow для:
- Массовой генерации изображений
- Оптимизации существующих изображений
- Миграции на внешнее хранилище

---

**Версия**: 1.0.0  
**Последнее обновление**: 2024-01-XX
