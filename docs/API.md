# Mini CRM API Documentation

## Обзор

Mini CRM Backend предоставляет RESTful API для управления контактами, сделками, задачами и аналитикой в контексте multi-tenant CRM системы.

**Base URL:** `http://localhost:8000`

**API Version:** `v1`

**Interactive Documentation:**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## Аутентификация

API использует JWT (JSON Web Tokens) для аутентификации.

### Получение токена

```http
POST /api/v1/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "secure_password",
  "name": "John Doe"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "refresh_token": "eyJhbGc...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "email": "user@example.com",
    "name": "John Doe"
  }
}
```

### Использование токена

Все защищенные endpoints требуют заголовок:

```http
Authorization: Bearer <access_token>
X-Organization-Id: <organization_id>
```

### Обновление токена

```http
POST /api/v1/auth/refresh
Content-Type: application/json

{
  "refresh_token": "eyJhbGc..."
}
```

## Endpoints

### 🔐 Authentication (`/api/v1/auth`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/register` | Регистрация нового пользователя |
| POST | `/login` | Вход в систему |
| POST | `/refresh` | Обновление access token |
| GET | `/me` | Получить текущего пользователя |
| GET | `/me/organizations` | Получить организации пользователя |

### 👥 Contacts (`/api/v1/contacts`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Список контактов (с фильтрами) |
| POST | `/` | Создать контакт |
| GET | `/{id}` | Получить контакт |
| PATCH | `/{id}` | Обновить контакт |
| DELETE | `/{id}` | Удалить контакт |

**Query параметры для списка:**
- `skip` - пропустить N записей (pagination)
- `limit` - лимит записей (default: 20)

### 💼 Deals (`/api/v1/deals`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Список сделок (с фильтрами) |
| POST | `/` | Создать сделку |
| GET | `/{id}` | Получить сделку |
| PATCH | `/{id}` | Обновить сделку |
| DELETE | `/{id}` | Удалить сделку |
| POST | `/{id}/stage` | Изменить стадию сделки |
| POST | `/{id}/close` | Закрыть сделку (won/lost) |

**Статусы сделок:**
- `new` - Новая
- `in_progress` - В работе
- `won` - Выиграна
- `lost` - Проиграна

**Стадии воронки:**
- `qualification` - Квалификация
- `proposal` - Предложение
- `negotiation` - Переговоры
- `closed` - Закрыта

### ✅ Tasks (`/api/v1/tasks`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Список задач (с фильтрами) |
| POST | `/` | Создать задачу |
| GET | `/{id}` | Получить задачу |
| PATCH | `/{id}` | Обновить задачу |
| DELETE | `/{id}` | Удалить задачу |
| POST | `/{id}/complete` | Отметить задачу выполненной |

### 📊 Activities (`/api/v1/activities`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/deals/{deal_id}` | История активности по сделке |

**Типы активностей:**
- `deal_created` - Сделка создана
- `deal_updated` - Сделка обновлена
- `stage_changed` - Изменена стадия
- `deal_won` - Сделка выиграна
- `deal_lost` - Сделка проиграна
- `note_added` - Добавлена заметка
- `email_sent` - Отправлен email
- `call_made` - Совершен звонок
- `meeting_scheduled` - Назначена встреча

### 📈 Analytics (`/api/v1/analytics`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/summary` | Общая статистика |
| GET | `/funnel` | Воронка продаж |
| GET | `/by-status` | Сделки по статусам |
| GET | `/performance` | Производительность сотрудников |

**Кеширование:** Analytics endpoints кешируются на 60 секунд.

### 👥 Members (`/api/v1/members`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Список членов организации |
| POST | `/invite` | Пригласить нового члена |
| PATCH | `/{user_id}/role` | Изменить роль |
| DELETE | `/{user_id}` | Удалить из организации |

**Роли:**
- `owner` - Владелец (полный доступ)
- `admin` - Администратор (управление членами)
- `manager` - Менеджер (CRUD контактов, сделок)
- `member` - Участник (только чтение)

## RBAC Матрица прав

| Действие | Owner | Admin | Manager | Member |
|----------|-------|-------|---------|--------|
| Просмотр контактов | ✅ | ✅ | ✅ | ✅ |
| Создание контактов | ✅ | ✅ | ✅ | ❌ |
| Редактирование контактов | ✅ | ✅ | ✅ | ❌ |
| Удаление контактов | ✅ | ✅ | ✅ | ❌ |
| Просмотр сделок | ✅ | ✅ | ✅ | ✅ |
| Создание сделок | ✅ | ✅ | ✅ | ❌ |
| Редактирование своих сделок | ✅ | ✅ | ✅ | ❌ |
| Редактирование чужих сделок | ✅ | ✅ | ❌ | ❌ |
| Удаление сделок | ✅ | ✅ | ❌ | ❌ |
| Управление задачами | ✅ | ✅ | ✅ | ❌ |
| Просмотр аналитики | ✅ | ✅ | ✅ | ✅ |
| Приглашение членов | ✅ | ✅ | ❌ | ❌ |
| Изменение ролей | ✅ | ✅ | ❌ | ❌ |
| Удаление членов | ✅ | ✅ | ❌ | ❌ |

## Коды ответов

| Code | Description |
|------|-------------|
| 200 | OK - Успешный запрос |
| 201 | Created - Ресурс создан |
| 400 | Bad Request - Неверный запрос |
| 401 | Unauthorized - Не авторизован |
| 403 | Forbidden - Нет прав доступа |
| 404 | Not Found - Ресурс не найден |
| 409 | Conflict - Конфликт бизнес-логики |
| 422 | Unprocessable Entity - Ошибка валидации |
| 500 | Internal Server Error - Внутренняя ошибка |

## Формат ошибок

Все ошибки возвращаются в едином формате:

```json
{
  "error": "error_type",
  "message": "Human readable error message"
}
```

**Примеры:**

```json
{
  "error": "unauthorized",
  "message": "Invalid credentials"
}
```

```json
{
  "error": "forbidden",
  "message": "You don't have permission to perform this action"
}
```

```json
{
  "error": "validation_error",
  "message": "Invalid request data",
  "details": [
    {
      "loc": ["body", "email"],
      "msg": "Invalid email format",
      "type": "value_error"
    }
  ]
}
```

## Pagination

Endpoints со списками поддерживают pagination:

**Request:**
```http
GET /api/v1/contacts?skip=0&limit=20
```

**Response:**
```json
{
  "items": [...],
  "total": 100,
  "page": 1,
  "page_size": 20
}
```

## Rate Limiting

На данный момент rate limiting не реализован, но рекомендуется:
- Не более 100 запросов в минуту для обычных endpoints
- Не более 10 запросов в минуту для analytics endpoints

## Postman Collection

Готовая Postman коллекция доступна в:
```
docs/postman/CRM_API.postman_collection.json
```

Импортируйте её в Postman для быстрого тестирования API.

## Примеры использования

### Полный flow создания сделки

```bash
# 1. Регистрация
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"password","name":"Test User"}'

# 2. Получить организации
curl http://localhost:8000/api/v1/auth/me/organizations \
  -H "Authorization: Bearer <token>"

# 3. Создать контакт
curl -X POST http://localhost:8000/api/v1/contacts \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{"name":"John Doe","email":"john@example.com","phone":"+1234567890"}'

# 4. Создать сделку
curl -X POST http://localhost:8000/api/v1/deals \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{"title":"Big Deal","contact_id":1,"amount":10000,"currency":"USD"}'

# 5. Изменить стадию
curl -X POST http://localhost:8000/api/v1/deals/1/stage \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{"stage":"proposal"}'

# 6. Закрыть сделку
curl -X POST http://localhost:8000/api/v1/deals/1/close \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{"won":true}'

# 7. Посмотреть аналитику
curl http://localhost:8000/api/v1/analytics/summary \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1"
```

## Дополнительная информация

- Все timestamps в UTC
- Все decimal поля (amount) в формате string для точности
- Email адреса уникальны в рамках организации
- При удалении сделки удаляются все связанные задачи и активности (CASCADE)

