# 📸 Быстрый старт: Работа с изображениями

## ✅ Что добавлено

1. **Миграция БД** - таблица `news_images` и поля в `pending_news`
2. **API endpoints** - загрузка, получение, генерация изображений
3. **AI генерация** - workflow для создания изображений через DALL-E
4. **Автоматическая оптимизация** - сжатие и изменение размера
5. **Хранилище** - Docker volume для изображений

## 🚀 3 способа добавить изображение

### Способ 1: Загрузка через API

```bash
curl -X POST https://your-domain.com/api/news/123/image \
  -F "image=@/path/to/image.jpg"
```

### Способ 2: AI генерация

```bash
curl -X POST https://your-domain.com/api/news/123/generate-image
```

Workflow автоматически создаст изображение на основе заголовка и описания новости.

### Способ 3: Через n8n workflow

Импортируйте `workflows/05_generate_news_image.json` и настройте автоматическую генерацию.

## 📝 Минимальный пример

### JavaScript

```javascript
// Загрузить изображение
const formData = new FormData();
formData.append('image', fileInput.files[0]);

fetch(`/api/news/${newsId}/image`, {
  method: 'POST',
  body: formData
})
.then(res => res.json())
.then(data => {
  console.log('Image URL:', data.url);
});

// Сгенерировать через AI
fetch(`/api/news/${newsId}/generate-image`, {
  method: 'POST'
})
.then(res => res.json())
.then(data => {
  console.log('Generation started:', data);
});
```

## 🔧 Настройка

1. **Запустите миграцию:**
   ```bash
   docker compose exec postgres psql -U aicontentos -d aicontentos -f /docker-entrypoint-initdb.d/005_news_images.sql
   ```

2. **Импортируйте workflow:**
   - Откройте n8n: `http://localhost:5678`
   - Импортируйте `workflows/05_generate_news_image.json`
   - Настройте OpenAI credentials
   - Активируйте workflow

3. **Проверьте API:**
   ```bash
   curl http://localhost/api/news/1/images
   ```

## 📚 Подробнее

См. [docs/IMAGES_SETUP.md](IMAGES_SETUP.md) для:
- Полное описание API
- Примеры для разных языков
- Настройка автоматической генерации
- Мониторинг и статистика
- Troubleshooting
