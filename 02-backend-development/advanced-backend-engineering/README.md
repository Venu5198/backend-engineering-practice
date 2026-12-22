# Advanced Backend Engineering Platform

Local-first, production-style E-commerce backend built with **FastAPI**, **PostgreSQL 17**, **MongoDB 8.0**, **Redis 7**, **SQLAlchemy 2.x**, **Alembic**, **PyMongo Async**, **HTTPX**, **Pytest**, **Ruff**, and **Docker Compose**.

## Architecture

```text
Host (PowerShell / Pytest / HTTPX)
  ├── User Service    :8001 ──► PostgreSQL (user_db, host :5433)
  │                         └──► Redis      (:6379) [login rate limit + refresh JTI store]
  ├── Product Service :8002 ──► MongoDB    (product_db, host :27018) [atomic inventory + indexes]
  │                         └──► Redis      (:6379) [cache-aside + invalidation + API rate limit]
  └── Order Service   :8003 ──► PostgreSQL (order_db, host :5433) [orders, items, status history]
                            ├──► Redis      (:6379) [order cache + counters + event queue]
                            └──► HTTPX ──► Product Service (:8002) [reserve/restore Saga]
```

Host ports `5433` and `27018` are used intentionally so existing local Windows services on `5432` and `27017` remain untouched.

## Folder Structure

```text
advanced-backend-engineering/
├── docker-compose.yml              # Redis, MongoDB, Postgres + 3 FastAPI services
├── .env.example                    # Environment template (no real secrets)
├── pyproject.toml                  # Ruff + Pytest configuration
├── requirements.txt                # Pinned Python 3.14-compatible deps
├── shared/                         # Logging, error handlers, JWT/Argon2, Redis helpers, middleware
├── services/
│   ├── user-service/               # FastAPI + Postgres (Alembic) + Redis
│   ├── product-service/            # FastAPI + MongoDB (PyMongo Async) + Redis
│   └── order-service/              # FastAPI + Postgres (Alembic) + Redis + HTTPX Saga
├── infrastructure/                 # redis.conf, init-mongo.js, init-postgres.sql
├── scripts/                        # Redis, MongoDB, SQL labs, E2E test, cache benchmark
├── tests/unit/                     # Security, Redis helpers, and Saga compensation unit tests
└── docs/                           # Database architecture & security review notes
```

## Quick Start (Windows PowerShell)

1. Copy `.env.example` to `.env` and fill in strong local passwords and `JWT_SECRET_KEY`:
   ```powershell
   Set-Location "C:\practice\backend-engineering-practice\02-backend-development\advanced-backend-engineering"
   Copy-Item .env.example .env
   notepad .env
   ```
2. Build and start all 6 containers:
   ```powershell
   docker compose up -d --build
   docker compose ps
   ```
3. Create the virtual environment and install dependencies (Python 3.14):
   ```powershell
   C:\Python314\python.exe -m venv .venv
   uv pip install --python .\.venv\Scripts\python.exe -r requirements.txt
   ```
4. Verify unit tests, lint, live E2E workflows, and cache benchmark:
   ```powershell
   .\.venv\Scripts\pytest.exe -v
   .\.venv\Scripts\ruff.exe check .
   .\.venv\Scripts\python.exe scripts\e2e_workflow_test.py
   .\.venv\Scripts\python.exe scripts\benchmark_cache.py
   ```
5. Stop containers (add `-v` only if you want to wipe database volumes):
   ```powershell
   docker compose down
   ```

## Key API Endpoints

| Service | Port | Endpoints |
|---|---|---|
| **User Service** | `8001` | `GET /health`, `POST /api/v1/auth/{register,login,refresh,logout}`, `GET/PATCH /api/v1/users/me`, `GET /api/v1/users` (admin) |
| **Product Service** | `8002` | `GET /health`, `POST/GET /api/v1/products`, `GET/PATCH/DELETE /api/v1/products/{sku}`, `GET /api/v1/products/analytics/categories`, `POST /api/v1/products/{sku}/{reserve,restore}` |
| **Order Service** | `8003` | `GET /health`, `POST/GET /api/v1/orders`, `GET /api/v1/orders/{id}`, `PATCH /api/v1/orders/{id}/status` (admin), `POST /api/v1/orders/{id}/cancel` |

Interactive OpenAPI docs: `http://127.0.0.1:8001/docs`, `:8002/docs`, `:8003/docs`.

## Verified Results

- **Unit tests (`pytest`):** `9 passed in 3.95s` (Argon2id/JWT, Redis cache/rate limit/degradation, Saga rollback)
- **Lint (`ruff check .`):** `All checks passed!`
- **E2E workflow test (`scripts/e2e_workflow_test.py`):** all 15 workflows passing against 6 healthy Docker containers (auth, RBAC, refresh rotation, cache MISS/HIT, atomic stock reserve, over-order `409`, cancel + stock restore + cache invalidation)
- **Live cache benchmark:** MongoDB cold `MISS`: `9.25 ms` vs Redis warm `HIT` (`n=30`): avg `6.36 ms`, p50 `6.32 ms`, p95 `7.49 ms`
- **Database labs:**
  - `scripts/redis_01_fundamentals.py` .. `redis_03_rate_limit_and_queue.py` (`MISS 96.3 ms` -> `HIT 1.9 ms`)
  - `scripts/mongo_01_crud_and_indexes.py`, `mongo_02_aggregation_and_atomic.py` (`IXSCAN`, atomic concurrent reserve)
  - `scripts/sql/01_schema_and_crud.sql` .. `03_transactions_explain.sql` (`Seq Scan 2.858 ms` -> `Bitmap Index Scan 0.375 ms`)

## Further Reading

- [Database Architecture & Trade-offs](docs/database-architecture.md)
- [Security Review](docs/security-review.md)
