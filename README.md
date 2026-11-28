<div align="center">

# Todo API

**A production-grade, layered REST API built with FastAPI, SQLAlchemy, and PostgreSQL**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0+-D71F00?logo=sqlalchemy&logoColor=white)](https://www.sqlalchemy.org/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-4169E1?logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)](https://www.docker.com/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](#license)

</div>

---

## Overview

**Todo API** is a modern, multi-user Task Management backend built entirely on **FastAPI** and **SQLAlchemy**. It features a strict separation of concerns (Routes → Services → Models), secure JWT authentication with **Refresh Token Rotation**, automated database migrations via Alembic, and a consistent global error envelope.

---

## Screenshots

<div align="center">

**Interactive API Documentation (Swagger UI)**

<img src="docs/screenshots/swagger.png" alt="Swagger UI" width="850"/>

</div>

---

## Key Features

### Architecture & Engineering
- **Layered Architecture**: Controllers (`routes.py`) are kept extremely thin. All business logic, database transactions, and validation are encapsulated in the `services.py` layer.
- **Global Exception Envelope**: A centralized exception handler (`common/exceptions.py`) catches all `HTTPException`, `RequestValidationError` (422), and unhandled `Exception` (500) errors, returning a consistent `{"success": false, ...}` JSON structure.
- **Dependency Injection**: Clean use of FastAPI's `Depends` for database sessions (`get_db`) and authentication (`get_current_user`).
- **Strict Pydantic v2 Usage**: Separate schemas for `Create`, `Put`, `Patch`, and `Response`, ensuring safe input validation and predictable outputs.

### Authentication & Security
- **JWT Authentication**: Access and Refresh tokens using `PyJWT`.
- **Refresh Token Rotation**: On `/token/refresh`, the old refresh token is immediately revoked, and a new pair is issued.
- **Hashed Tokens**: Refresh tokens are securely stored in the database as **SHA-256 hashes**, not plain text.
- **Password Security**: Passwords are hashed using `bcrypt` via `passlib`.
- **Strict Validation**: Token verification checks `exp`, `sub`, `token_type`, and user `is_active` status.

### Task Management Domain
- **Multi-User Isolation**: All task queries are strictly scoped to the authenticated user (`user_id`), preventing cross-user data leaks.
- **Full CRUD**: Create, Read (List & Detail), Update (Full `PUT` and Partial `PATCH`), and Delete tasks.
- **Pagination**: Built-in pagination for task lists (`page`, `page_size`) with metadata (`total`, `pages`, `has_next`, `has_prev`).
- **Cascade Deletion**: Deleting a user automatically deletes their tasks and refresh tokens (`ondelete="CASCADE"`).

### Infrastructure & DevOps
- **Sync SQLAlchemy 2.0**: Configured with `pool_pre_ping=True`, `pool_recycle=1800`, and tuned pool sizes for production stability.
- **Alembic Migrations**: Fully configured Alembic setup for database version control.
- **Dockerized**: Multi-stage Dockerfiles (Dev & Prod) and Docker Compose configurations for local and stage environments.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language / Framework | Python 3.12, FastAPI |
| Database ORM | SQLAlchemy 2.0 (Sync) |
| Database | PostgreSQL 16 |
| Migrations | Alembic |
| Validation | Pydantic v2, pydantic-settings |
| Authentication | PyJWT, Passlib (bcrypt), HTTPBearer |
| API Docs | fastapi-swagger (OpenAPI 3.0) |
| Server (prod) | FastAPI CLI (powered by Uvicorn) |
| Containerization | Docker & Docker Compose |
| Code Quality | Black, Ruff, isort, autoflake (wired via `Makefile`) |

---

## Project Structure

The project follows a modular, per-app architecture. Every domain app is self-contained and exposes a clean interface:

```text
.
├── core/
│   ├── account/                 # Auth domain (users, tokens)
│   │   ├── routes/              # FastAPI routers (auth.py, token.py)
│   │   ├── managers.py          # JWT generation & verification
│   │   ├── models.py            # UserModel, RefreshTokenModel
│   │   ├── schemas.py           # Pydantic schemas
│   │   └── services.py          # AuthService, TokenService
│   ├── todo/                    # Task domain
│   │   ├── routes.py            # FastAPI router for tasks
│   │   ├── models.py            # TaskModel
│   │   ├── schemas.py           # Pydantic schemas
│   │   └── services.py          # TaskService (business logic)
│   ├── common/                  # Shared abstractions
│   │   ├── exceptions.py        # Global exception handlers (Envelope)
│   │   └── models.py            # BaseModel, TimestampedModel
│   ├── config/                  # Configuration
│   │   ├── database.py          # SQLAlchemy engine & session
│   │   └── settings.py          # Pydantic settings (.env loader)
│   ├── dependencies/            # DI containers
│   │   ├── auth.py              # get_current_user
│   │   └── database.py          # get_db
│   ├── migrations/              # Alembic migrations
│   │   ├── env.py
│   │   ├── script.py.mako
│   │   └── versions/
│   ├── main.py                  # App entrypoint
│   ├── alembic.ini              # Alembic config
│   ├── Makefile                 # Code quality commands
│   ├── pyproject.toml           # Tooling configs (Black, Ruff, isort)
│   └── requirements.txt         # App dependencies
├── dockerfiles/
│   ├── dev/
│   │   └── Dockerfile
│   └── prod/
│       └── Dockerfile
├── docs/
│   └── screenshots/
│       └── swagger.png
├── envs/
│   ├── dev/
│   │   └── fastapi/
│   │       └── .env.sample
│   └── prod/
│       ├── fastapi/
│       └── postgres/
├── docker-compose.yml
├── docker-compose-stage.yml
├── README.md
└── requirements.txt
```

---

## Getting Started (Docker — recommended)

### Prerequisites
- Docker & Docker Compose
- Git

### 1. Clone the repository
```bash
git clone https://github.com/azxmahdi/fastapi-todo.git
cd fastapi-todo/
```

### 2. Configure environment variables
Copy the sample environment file and adjust the values if necessary:

```bash
cp envs/dev/fastapi/.env.sample envs/dev/fastapi/.env
```

Make sure it contains the following keys:

```env
DATABASE_URL=postgresql+psycopg://user:password@db:5432/postgres
SECRET_KEY=change-me-to-a-strong-32-char-secret
ACCESS_TOKEN_EXPIRATION=600
REFRESH_TOKEN_EXPIRATION=864000
DEBUG=true
APP_NAME="Todo API"
ALGORITHM="HS256"
```

### 3. Build & run (development)
```bash
docker compose up --build
```

This will spin up:

| Service | Description | Port |
|---|---|---|
| `backend` | FastAPI dev server | `8000` |
| `db` | PostgreSQL 16 | `5432` |
| `pgadmin` | PostgreSQL GUI | `5050` |

### 4. Run database migrations
Since the backend container has the source code mounted, run Alembic inside it:

```bash
docker compose exec backend alembic upgrade head
```

### 5. Open the app
- **Swagger UI**: http://localhost:8000/swagger
- **OpenAPI schema**: http://localhost:8000/openapi.json

---

## Environment Variables

| Variable | Description | Default |
|---|---|---|
| `DATABASE_URL` | PostgreSQL connection string (psycopg3) | — (required) |
| `SECRET_KEY` | JWT secret key (min 32 chars) | — (required) |
| `ACCESS_TOKEN_EXPIRATION` | Access token TTL (seconds) | — (required) |
| `REFRESH_TOKEN_EXPIRATION` | Refresh token TTL (seconds) | — (required) |
| `APP_NAME` | Application title (shown in Swagger) | — (required) |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `DEBUG` | Debug mode (enables SQL logging) | `False` |

---

## API Documentation

The API is fully documented via **OpenAPI 3.0** and interactive Swagger UI.
- **Swagger UI** → `/swagger`
- **Raw OpenAPI schema** → `/openapi.json`

### Error Envelope
While successful responses return raw Pydantic schemas, **all errors** follow a consistent structure via global exception handlers:

```json
{
  "success": false,
  "status_code": 401,
  "message": "Token expired",
  "path": "/tasks"
}
```

For Pydantic validation errors (422), an `errors` array is also included:
```json
{
  "success": false,
  "status_code": 422,
  "message": "Data is not valid",
  "errors": [
    {
      "field": "body.password",
      "message": "String should have at least 8 characters",
      "type": "string_too_short"
    }
  ],
  "path": "/account/auth/registration"
}
```

### Authentication Flow
1. **Register**: `POST /account/auth/registration` → Returns access & refresh tokens.
2. **Login**: `POST /account/auth/login` → Returns access & refresh tokens.
3. **Authorize**: Click the green **Authorize** button in Swagger and enter `Bearer <access_token>`.
4. **Refresh**: `POST /account/token/refresh` → Rotates the token pair.

### Endpoint Groups

| Group | Base path | Endpoints |
|---|---|---|
| **Tasks** | `/tasks` | GET (list/detail), POST, PUT, PATCH, DELETE |
| **Auth** | `/account/auth` | registration, login, logout |
| **Token** | `/account/token` | refresh, verify |

---

## Code Quality

Linting and formatting are wired up through the `Makefile`. You can run them from inside the `core/` directory or via Docker:

```bash
make format   # black + isort
make lint     # ruff check
make fix      # autoflake + ruff --fix + black + isort
make check    # black --check + isort --check-only + ruff check (CI-friendly)
make clean    # remove __pycache__, .pyc, and .ruff_cache
```

Configuration for all of these tools lives in `pyproject.toml`.

---

## Roadmap Ideas
- [ ] Add `pytest` test suite (Unit tests for services + Integration tests for API)
- [ ] Implement a unified response envelope for *successful* responses (e.g., `{success: true, data: ...}`)
- [ ] Migrate to Async SQLAlchemy (`asyncpg` / `asyncio`)
- [ ] Add Redis caching for frequent reads (e.g., user profiles)
- [ ] CI/CD pipeline (GitHub Actions) for automated tests & deployment
- [ ] Add rate limiting (e.g., `slowapi`) for auth endpoints

---

## License

This project is licensed under the **MIT License** — feel free to use it for learning or as a foundation for your own API.
