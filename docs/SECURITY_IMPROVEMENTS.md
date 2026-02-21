# 🔐 Улучшения безопасности

Документ описывает добавленные улучшения безопасности в версии 1.0.1.

## ✅ Что добавлено

### 1. JWT Аутентификация

**Все API теперь защищены JWT токенами:**

- ✅ `news_api.py` - JWT для загрузки/генерации изображений
- ✅ `config_api.py` - JWT для всех операций управления
- ✅ `seo_api.py` - JWT для проверки SEO и уникальности
- ✅ `auth_api.py` - новый сервис для аутентификации

**Endpoints:**
- `POST /api/auth/login` - получение JWT токена
- `GET /api/auth/verify` - проверка токена

### 2. Admin Panel Security

**Добавлена аутентификация:**

- ✅ Login страница (`/admin/login.html`)
- ✅ JWT токены хранятся в localStorage
- ✅ Автоматическая проверка токена
- ✅ Автоматический logout при истечении токена
- ✅ Все API запросы используют Bearer token

### 3. Rate Limiting

**Защита от DDoS и злоупотреблений:**

- ✅ Flask-Limiter во всех API
- ✅ Nginx rate limiting
- ✅ Разные лимиты для разных endpoints:
  - Auth endpoints: 10-20 запросов/час
  - Config endpoints: 30-100 запросов/час
  - News endpoints: 50-100 запросов/час
  - SEO endpoints: 30-50 запросов/час

### 4. CORS Configuration

**Настроен CORS для безопасности:**

- ✅ Ограничение origins (через `ALLOWED_ORIGINS`)
- ✅ Разрешенные методы (GET, POST, PUT, DELETE)
- ✅ Разрешенные headers (Content-Type, Authorization)

---

## 🔧 Настройка

### Environment Variables

Добавьте в `.env`:

```bash
# JWT Secret (обязательно)
JWT_SECRET=your-very-secure-secret-key-min-32-chars

# Admin credentials
ADMIN_USERNAME=admin
ADMIN_PASSWORD=your-secure-password

# CORS origins (через запятую)
ALLOWED_ORIGINS=https://your-domain.com,https://admin.your-domain.com
```

### Генерация JWT Secret

```bash
# Linux/Mac
openssl rand -hex 32

# Windows PowerShell
-join ((48..57) + (65..90) + (97..122) | Get-Random -Count 32 | % {[char]$_})
```

---

## 📝 Использование

### Получение токена

```bash
curl -X POST http://localhost/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "username": "admin",
    "password": "admin123"
  }'
```

**Ответ:**
```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "Bearer",
  "user": {
    "username": "admin",
    "role": "admin"
  }
}
```

### Использование токена

```bash
curl -X GET http://localhost/api/config/sources \
  -H "Authorization: Bearer eyJ0eXAiOiJKV1QiLCJhbGc..."
```

### В JavaScript

```javascript
// Login
const response = await fetch('/api/auth/login', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ username: 'admin', password: 'admin123' })
});
const { access_token } = await response.json();

// Use token
const apiResponse = await fetch('/api/config/sources', {
  headers: { 'Authorization': `Bearer ${access_token}` }
});
```

---

## 🎯 Роли пользователей

### Admin
- Полный доступ ко всем endpoints
- Управление источниками (создание, удаление)
- Управление ключевыми словами
- Загрузка/генерация изображений

### User
- Просмотр новостей
- Просмотр источников
- Ограниченное управление

---

## 🚨 Важные замечания

1. **JWT_SECRET** - обязательно измените в production!
2. **ADMIN_PASSWORD** - используйте сильный пароль
3. **ALLOWED_ORIGINS** - ограничьте для production
4. **HTTPS** - обязательно используйте в production

---

## 🔄 Миграция с версии 1.0.0

Если у вас уже запущена версия 1.0.0:

1. Добавьте в `.env`:
   ```bash
   JWT_SECRET=your-secret-key
   ADMIN_USERNAME=admin
   ADMIN_PASSWORD=your-password
   ```

2. Перезапустите сервисы:
   ```bash
   docker compose restart
   ```

3. Войдите в Admin Panel:
   - Откройте `/admin/login.html`
   - Введите credentials из `.env`

---

**Версия**: 1.0.1  
**Дата**: 2024-01-XX
