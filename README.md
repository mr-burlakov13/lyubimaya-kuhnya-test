# Mini CRM Backend 🚀

Multi-tenant CRM backend service built with FastAPI, PostgreSQL, and modern Python stack.

## 📋 Features

- ✅ **Multi-tenant Architecture** - Organizations with role-based access control (RBAC)
- ✅ **Authentication & Authorization** - JWT tokens with access/refresh mechanism
- ✅ **RBAC** - 4 roles: Owner, Admin, Manager, Member with granular permissions
- ✅ **Contacts Management** - CRUD operations with email uniqueness per organization
- ✅ **Deals Management** - Full deal lifecycle with stages and statuses
- ✅ **Tasks** - Task management linked to deals
- ✅ **Activity Logging** - Automatic audit trail for all deal changes
- ✅ **Analytics** - Real-time analytics with in-memory caching
  - Deals summary (total, won, lost, active, win rate)
  - Sales funnel by stages
  - Deals by status
  - User performance metrics
- ✅ **Organization Members** - Invite, manage roles, remove members
- ✅ **Comprehensive Tests** - Unit and integration tests (36 tests)
- ✅ **API Documentation** - Auto-generated Swagger/OpenAPI docs
- ✅ **Docker** - Fully containerized with Docker Compose

## 🏗️ Tech Stack

- **Framework**: FastAPI (async)
- **Database**: PostgreSQL with asyncpg
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Authentication**: JWT (python-jose)
- **Password Hashing**: bcrypt
- **Validation**: Pydantic v2
- **Testing**: pytest, pytest-asyncio, httpx
- **Code Quality**: ruff, mypy
- **Containerization**: Docker, Docker Compose

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- (Optional) Python 3.11+ for local development

### 1. Clone and Setup

```bash
git clone <repository-url>
cd test_task
```

### 2. Start Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database on port 5432
- FastAPI application on port 8000

### 3. Run Migrations

Migrations run automatically on container startup. To run manually:

```bash
docker-compose exec app alembic upgrade head
```

### 4. Access API

- **API**: http://localhost:8000
- **Swagger Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 📖 API Usage

### Authentication

#### 1. Register

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@acme.com",
    "password": "SecurePass123",
    "name": "John Admin",
    "organization_name": "ACME Corp"
  }'
```

Response:
```json
{
  "access_token": "eyJ...",
  "refresh_token": "eyJ...",
  "token_type": "bearer"
}
```

#### 2. Login

```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@acme.com",
    "password": "SecurePass123"
  }'
```

### Working with Resources

All resource endpoints require:
- **Authorization header**: `Bearer <access_token>`
- **X-Organization-Id header**: Organization ID

#### Create Contact

```bash
curl -X POST http://localhost:8000/api/v1/contacts/ \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "email": "jane@example.com",
    "phone": "+1234567890"
  }'
```

#### Create Deal

```bash
curl -X POST http://localhost:8000/api/v1/deals/ \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "New Deal",
    "contact_id": 1,
    "amount": "50000.00",
    "currency": "USD",
    "status": "new",
    "stage": "qualification"
  }'
```

#### Get Analytics

```bash
curl -X GET http://localhost:8000/api/v1/analytics/ \
  -H "Authorization: Bearer <token>" \
  -H "X-Organization-Id: 1"
```

## 🧪 Testing

### Run All Tests

```bash
docker-compose exec app python -m pytest tests/ -v
```

### Run Unit Tests Only

```bash
docker-compose exec app python -m pytest tests/unit/ -v
```

### Run Integration Tests Only

```bash
docker-compose exec app python -m pytest tests/integration/ -v
```

### Test Coverage

```bash
docker-compose exec app python -m pytest tests/ --cov=src --cov-report=html
```

## 📦 Postman Collection

Import `CRM_API.postman_collection.json` into Postman for easy API testing.

The collection includes:
- All API endpoints
- Pre-configured requests
- Automatic token management
- Environment variables

## 🗂️ Project Structure

```
.
├── src/
│   ├── api/
│   │   ├── dependencies.py      # FastAPI dependencies
│   │   └── v1/                  # API v1 endpoints
│   │       ├── auth.py
│   │       ├── contacts.py
│   │       ├── deals.py
│   │       ├── tasks.py
│   │       ├── activities.py
│   │       ├── analytics.py
│   │       └── members.py
│   ├── core/
│   │   ├── config.py            # Settings
│   │   ├── database.py          # DB connection
│   │   ├── security.py          # JWT & password hashing
│   │   ├── cache.py             # In-memory cache
│   │   └── exceptions.py        # Custom exceptions
│   ├── models/                  # SQLAlchemy models
│   ├── repositories/            # Data access layer
│   ├── schemas/                 # Pydantic schemas
│   ├── services/                # Business logic
│   └── main.py                  # FastAPI app
├── tests/
│   ├── unit/                    # Unit tests
│   └── integration/             # Integration tests
├── alembic/                     # Database migrations
├── docker-compose.yml
├── Dockerfile
├── pyproject.toml               # Poetry dependencies
└── README.md
```

## 🔐 RBAC Permissions

| Role    | Permissions |
|---------|-------------|
| **Owner** | Full access, can manage owners |
| **Admin** | Manage members, view all resources, modify all deals |
| **Manager** | View all resources, modify all deals, cannot manage members |
| **Member** | View and modify only own resources |

## 📊 Data Models

### Deal Statuses
- `new` - Initial state
- `in_progress` - Active deal
- `won` - Successfully closed
- `lost` - Closed without success

### Deal Stages
- `qualification` - Initial qualification
- `proposal` - Proposal sent
- `negotiation` - In negotiation
- `closed` - Deal closed

### Activity Types
- `comment` - User comment
- `status_changed` - Status change
- `stage_changed` - Stage change
- `task_created` - Task created
- `task_completed` - Task completed
- `deal_created` - Deal created
- `deal_updated` - Deal updated
- `deal_won` - Deal won
- `deal_lost` - Deal lost
- `system` - System event

## 🔧 Development

### Local Development Setup

1. **Install dependencies**:
```bash
poetry install
```

2. **Set up environment**:
```bash
cp .env.example .env
# Edit .env with your settings
```

3. **Run migrations**:
```bash
alembic upgrade head
```

4. **Start development server**:
```bash
uvicorn src.main:app --reload
```

### Code Quality

**Linting**:
```bash
ruff check src/
```

**Type Checking**:
```bash
mypy src/
```

**Auto-fix**:
```bash
ruff check --fix src/
```

## 🐳 Docker Commands

### View Logs
```bash
docker-compose logs -f app
```

### Access Database
```bash
docker-compose exec db psql -U crm_user -d crm_db
```

### Restart Services
```bash
docker-compose restart
```

### Stop Services
```bash
docker-compose down
```

### Clean Everything
```bash
docker-compose down -v  # Removes volumes (data will be lost!)
```

## 🌐 Environment Variables

Create `.env` file:

```env
# Database
DATABASE_URL=postgresql+asyncpg://crm_user:crm_password@db:5432/crm_db

# Security
SECRET_KEY=your-secret-key-here-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080

# Application
APP_NAME=Mini CRM Backend
APP_VERSION=1.0.0
DEBUG=false
```

## 📈 Performance

- **Caching**: Analytics endpoints use in-memory cache (5-10 min TTL)
- **Database**: PostgreSQL with proper indexes
- **Async**: Fully asynchronous FastAPI + asyncpg
- **Connection Pooling**: SQLAlchemy async engine with pooling

## 🔒 Security

- ✅ Password hashing with bcrypt
- ✅ JWT tokens with expiration
- ✅ RBAC with granular permissions
- ✅ SQL injection protection (SQLAlchemy)
- ✅ Input validation (Pydantic)
- ✅ CORS configuration
- ✅ Rate limiting ready (can be added with slowapi)

## 🚧 Future Enhancements

- [ ] Email notifications
- [ ] Webhooks
- [ ] File attachments
- [ ] Advanced search & filters
- [ ] Export to CSV/Excel
- [ ] Rate limiting
- [ ] Redis caching
- [ ] Celery for background tasks
- [ ] Frontend (React/Vue)
- [ ] Deployment scripts

## 📝 API Endpoints Summary

### Authentication
- `POST /api/v1/auth/register` - Register user
- `POST /api/v1/auth/login` - Login
- `POST /api/v1/auth/refresh` - Refresh token
- `GET /api/v1/auth/me` - Get current user
- `GET /api/v1/auth/me/organizations` - Get user organizations

### Contacts
- `POST /api/v1/contacts/` - Create contact
- `GET /api/v1/contacts/` - List contacts
- `GET /api/v1/contacts/{id}` - Get contact
- `PATCH /api/v1/contacts/{id}` - Update contact
- `DELETE /api/v1/contacts/{id}` - Delete contact

### Deals
- `POST /api/v1/deals/` - Create deal
- `GET /api/v1/deals/` - List deals
- `GET /api/v1/deals/{id}` - Get deal
- `PATCH /api/v1/deals/{id}` - Update deal
- `DELETE /api/v1/deals/{id}` - Delete deal
- `POST /api/v1/deals/{id}/close` - Close deal

### Tasks
- `POST /api/v1/tasks/` - Create task
- `GET /api/v1/tasks/` - List tasks
- `GET /api/v1/tasks/{id}` - Get task
- `PATCH /api/v1/tasks/{id}` - Update task
- `POST /api/v1/tasks/{id}/toggle` - Toggle task status
- `DELETE /api/v1/tasks/{id}` - Delete task

### Activities
- `GET /api/v1/activities/deals/{deal_id}` - List deal activities
- `GET /api/v1/activities/` - List organization activities
- `POST /api/v1/activities/deals/{deal_id}/comments` - Add comment

### Analytics
- `GET /api/v1/analytics/summary` - Deals summary
- `GET /api/v1/analytics/funnel` - Sales funnel
- `GET /api/v1/analytics/by-status` - Deals by status
- `GET /api/v1/analytics/user-performance` - User performance
- `GET /api/v1/analytics/` - Complete analytics

### Members
- `GET /api/v1/members/` - List members
- `POST /api/v1/members/invite` - Invite member
- `PATCH /api/v1/members/{user_id}` - Update member role
- `DELETE /api/v1/members/{user_id}` - Remove member

## 📄 License

MIT License

## 👨‍💻 Author

Pavel Burlakov

---

**Happy Coding! 🎉**
