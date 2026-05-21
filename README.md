# FastAPI Backend Template

A small backend-only FastAPI starter with the parts I tend to want in every API:

- FastAPI app factory with versioned routers
- Pydantic settings from environment variables and `.env`
- SQLModel models with Alembic migrations
- PostgreSQL for normal development, SQLite-friendly tests
- Small SQLModel CRUD helpers that take an explicit `Session`
- Cookie-based JWT auth with a reusable auth context dependency
- Health and readiness endpoints
- Pytest, Ruff, Docker, Docker Compose, and GitHub Actions

This is intentionally not a full-stack template. If you want React, generated clients, email recovery, Traefik, and production deployment docs, use the official [FastAPI Full Stack Template](https://github.com/fastapi/full-stack-fastapi-template).

## Start A New Project

Use GitHub's template button, or clone it directly:

```bash
git clone https://github.com/VargasDevelopment/fastapi-backend-template.git my-api
cd my-api
rm -rf .git
git init
```

Install dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
```

Start Postgres and run migrations:

```bash
docker compose up -d db
alembic upgrade head
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Open:

- API docs: http://localhost:8000/docs
- Health: http://localhost:8000/health

## Auth

The template keeps only the reusable part of the IndiFlow auth approach:

- a `User` model
- a signed JWT stored in an HTTP-only cookie
- a `get_current_user` dependency
- a logout route that clears the cookie

It does not include Google OAuth, invitations, seed passes, realtime tokens, or org/project RBAC. Those are product decisions, not a good default for every backend.

For local development, `/api/v1/auth/dev-login` creates or finds a user by email and sets the auth cookie. Disable it outside local development by setting:

```env
AUTH_ENABLE_DEV_LOGIN=false
```

When adding a real provider, keep the same final step: verify the provider token, get or create the local `User`, then call `issue_login_cookie`.

## Database Helpers

The template includes generic helpers in `app.db.crud`:

- `create(session, Model, data)`
- `get(session, Model, id)`
- `get_by(session, Model, **filters)`
- `list_all(session, Model, limit=100, offset=0, **filters)`
- `paginate(session, Model, limit=100, offset=0, **filters)`
- `update(session, instance, data)`
- `delete_by_id(session, Model, id)`
- `delete_where(session, Model, **filters)`
- `exists(session, Model, **filters)`

They intentionally take an explicit `Session` instead of importing a global engine. That keeps tests and transaction boundaries straightforward.

## Commands

```bash
pytest
ruff check .
ruff format .
alembic revision --autogenerate -m "describe change"
alembic upgrade head
```
