# Task 07: Full-Stack Docker Compose (NGINX + FastAPI + PostgreSQL)

Combine NGINX, a FastAPI backend, and PostgreSQL into one Compose stack with segmented networks, named volume persistence, environment configuration, and health-gated startup ordering.

## Files

- `compose.yaml` — orchestrates `db`, `api`, and `nginx` across `frontend` and `backend` (`internal: true`) networks with named volume `pgdata`.
- `.env.example` — template environment variables (defaults are safe local-only fallbacks).
- `api/main.py` — FastAPI app using `psycopg` (`GET /`, `GET /health`, `GET /items`, `POST /items`).
- `api/requirements.txt` — pinned `fastapi`, `uvicorn[standard]`, `psycopg[binary]`.
- `api/Dockerfile` — optimized `python:3.12-slim` non-root image with BuildKit pip cache.
- `nginx/nginx.conf` — reverse proxy forwarding all requests to `http://api:8000`.

## Startup Ordering & Dependencies

Plain `depends_on: [db]` only waits for the container to **start**, not for PostgreSQL to accept connections. This stack uses `condition: service_healthy` at every tier:

1. `db` starts first and runs `pg_isready` until `healthy`.
2. `api` waits for `db` healthy, creates the `items` table on startup, and probes `GET /health` (`SELECT 1`).
3. `nginx` waits for `api` healthy, then exposes host port `8087`.

## Run & Verify

```powershell
docker compose config --quiet
docker compose up -d --build --wait
docker compose ps
Invoke-WebRequest -UseBasicParsing http://localhost:8087/
Invoke-WebRequest -UseBasicParsing http://localhost:8087/health
Invoke-WebRequest -UseBasicParsing -Method POST -ContentType "application/json" -Body '{"name":"compose-item-1"}' http://localhost:8087/items
Invoke-WebRequest -UseBasicParsing http://localhost:8087/items
docker compose down -v
```

## Measured Output

- `docker compose config --quiet` → exit `0`.
- `docker compose up -d --build --wait` started in exact dependency order: `db` (Healthy) → `api` (Healthy) → `nginx` (Healthy).
- `GET /` → `{"service":"task07-api","status":"running"}`
- `GET /health` → `{"status":"healthy","database":"connected"}`
- `POST /items` → `{"id":1,"name":"compose-item-1"}`
- `GET /items` → `[{"id":1,"name":"compose-item-1"}]`
- Clean teardown with `docker compose down -v` removed containers, networks, and `pgdata` volume.
