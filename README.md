# FastAPI Auth App

Sample FastAPI project with folder structure and simple JWT authentication.

## Structure

- **`app/main.py`** – FastAPI entry point
- **`app/api/v1/`** – Versioned API (auth, users, health)
- **`app/core/`** – Config, logging, security, middleware, exceptions
- **`app/db/`** – SQLAlchemy engine, session, init_db, migrations
- **`app/models/`** – ORM models (User, Role, AuditLog)
- **`app/repositories/`** – DB access layer
- **`app/services/`** – Business logic (auth, user, email)
- **`app/schemas/`** – Pydantic DTOs
- **`app/common/`** – Responses, constants, enums, permissions
- **`app/utils/`** – Helpers (datetime, pagination, uuid, validators)
- **`app/templates/`** – Jinja email templates
- **`app/tasks/`** – Background tasks (Celery stub)
- **`app/tests/`** – Pytest tests
- **`app/scripts/`** – One-off scripts (create_admin, migrate_data)

## Setup

```bash
python -m venv venv
source venv/bin/activate   # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Copy env example and set `SECRET_KEY` and `DATABASE_URL` if needed:

```bash
# Optional: copy env.example to .env and edit
# cp env.example .env
```

## Run

```bash
uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Docs: http://127.0.0.1:8000/docs

## Default data

On first run, the app creates tables and seeds:

- **Roles:** `user`, `admin`
- **Admin user:** `admin@example.com` / `admin123`

## Auth endpoints

| Method | Path | Description |
|--------|------|-------------|
| POST | `/api/v1/auth/login` | Login (email, password) → access token |
| POST | `/api/v1/auth/register` | Register new user |
| GET | `/api/v1/auth/me` | Current user (Bearer token) |

Use the token in the header: `Authorization: Bearer <access_token>`.

## Tests

```bash
# Use in-memory DB for tests
DATABASE_URL=sqlite:///:memory? pytest app/tests/ -v
```

## Scripts

```bash
# Create another admin (after DB exists)
ADMIN_EMAIL=admin2@example.com ADMIN_PASSWORD=secret python -m app.scripts.create_admin
```
