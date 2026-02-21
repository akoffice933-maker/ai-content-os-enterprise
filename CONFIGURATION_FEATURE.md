# ⚙️ Функциональность настройки источников новостей

## ✅ Что добавлено

### 1. База данных
- **Миграция `006_news_sources_config.sql`**:
  - Таблица `news_sources` - настройки источников новостей
  - Таблица `search_keywords` - ключевые слова для поиска
  - Таблица `search_queries` - сохраненные поисковые запросы
  - Таблица `user_news_preferences` - персональные настройки пользователей

### 2. Config API
- **`api/config_api.py`** - REST API для управления настройками:
  - `GET/POST/PUT/DELETE /api/config/sources` - управление источниками
  - `GET/POST/DELETE /api/config/keywords` - управление ключевыми словами
  - `GET/POST /api/config/queries` - управление поисковыми запросами
  - `GET/PUT /api/config/users/{id}/preferences` - настройки пользователей

### 3. Обновленный Workflow
- **`workflows/01_news_collection_configured.json`**:
  - Автоматически получает источники из БД
  - Автоматически получает ключевые слова из БД
  - Комбинирует их для поиска
  - Фильтрует результаты

### 4. Инфраструктура
- Docker сервис `config-api` в docker-compose.yml
- Nginx конфигурация для `/api/config/`
- Автоматическое выполнение миграции

## 🚀 Быстрый старт

1. **Миграция выполнится автоматически** при первом запуске
2. **Добавить источник:**
   ```bash
   curl -X POST http://localhost/api/config/sources \
     -H "Content-Type: application/json" \
     -d '{"name": "BBC", "source_type": "rss", "source_url": "http://feeds.bbci.co.uk/news/rss.xml", "is_active": true}'
   ```
3. **Добавить ключевое слово:**
   ```bash
   curl -X POST http://localhost/api/config/keywords \
     -H "Content-Type: application/json" \
     -d '{"keyword": "AI", "category": "technology", "priority": 10}'
   ```

## 📚 Документация

- [CONFIGURATION_GUIDE.md](docs/CONFIGURATION_GUIDE.md) - полное руководство
- [CONFIG_QUICKSTART.md](docs/CONFIG_QUICKSTART.md) - быстрый старт

## 🎯 Кто настраивает контент?

1. **Администратор** - через API или веб-интерфейс
2. **Пользователи** - через персональные настройки
3. **Автоматически** - через сохраненные поисковые запросы с расписанием

---

**Версия**: 1.0.0  
**Дата**: 2024-01-XX
