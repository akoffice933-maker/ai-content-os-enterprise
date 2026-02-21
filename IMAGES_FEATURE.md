# 📸 Функциональность работы с изображениями

## ✅ Что добавлено

### 1. База данных
- **Миграция `005_news_images.sql`**:
  - Таблица `news_images` для метаданных изображений
  - Поля в `pending_news`: `image_url`, `image_path`, `image_generated`, `image_source`
  - Индексы для быстрого поиска
  - Триггеры для автоматического обновления

### 2. API Endpoints
- `POST /api/news/{id}/image` - загрузка изображения
- `GET /api/news/{id}/images` - получить все изображения новости
- `GET /api/images/{filename}` - получить файл изображения
- `POST /api/news/{id}/generate-image` - запрос на AI генерацию

### 3. Workflow для AI генерации
- **`workflows/05_generate_news_image.json`**:
  - Получает новость из БД
  - Генерирует изображение через DALL-E 3
  - Скачивает и оптимизирует изображение
  - Сохраняет в БД и обновляет новость
  - Логирует использование API

### 4. Автоматическая оптимизация
- Изменение размера до 1920px
- Сжатие JPEG с качеством 85%
- Конвертация в RGB
- Поддержка: JPG, PNG, GIF, WebP

### 5. Инфраструктура
- Docker volume `news_images` для хранения
- Nginx конфигурация для раздачи статики
- Обновленный Dockerfile с зависимостями для Pillow

## 🚀 Быстрый старт

1. **Миграция выполнится автоматически** при первом запуске
2. **Загрузить изображение:**
   ```bash
   curl -X POST http://localhost/api/news/1/image -F "image=@photo.jpg"
   ```
3. **Сгенерировать через AI:**
   ```bash
   curl -X POST http://localhost/api/news/1/generate-image
   ```

## 📚 Документация

- [IMAGES_SETUP.md](docs/IMAGES_SETUP.md) - полное руководство
- [IMAGES_QUICKSTART.md](docs/IMAGES_QUICKSTART.md) - быстрый старт

## 💰 Стоимость AI генерации

- DALL-E 3 Standard: ~$0.04 за изображение
- Автоматически отслеживается в `ai_api_usage` и `ai_cost_daily`

---

**Версия**: 1.0.0  
**Дата**: 2024-01-XX
