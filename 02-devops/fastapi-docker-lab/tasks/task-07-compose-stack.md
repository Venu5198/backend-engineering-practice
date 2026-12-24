# Task 7: Full-Stack Docker Compose (NGINX + FastAPI + PostgreSQL)

Combines the shared compiled FastAPI API (`Dockerfile` target `prod`), `postgres:17-alpine`, and `nginx:1.27-alpine` into a single Compose project with ordered health-gated startup, isolated networks, named volume, and environment configuration.

## Files

- [`../Dockerfile`](../Dockerfile) — unified multi-target Dockerfile (`dev` and `prod`)
- [`../compose.yaml`](../compose.yaml) — full-stack Compose definition
- [`../.env.example`](../.env.example) — environment variable template

## Measured Results

- Startup order observed live:
  1. `db` Started → Waiting → **Healthy**
  2. `api` Started → Waiting → **Healthy**
  3. `nginx` Started (`0.0.0.0:8080->80/tcp`)
- `GET http://127.0.0.1:8080/` → `200`
- `GET http://127.0.0.1:8080/api/` → `storage_mode: "postgres"`, `compiled_module: true`
- `GET http://127.0.0.1:8080/api/health/ready` → `{"status":"ready","database":"connected","storage_mode":"postgres"}`
- `GET http://127.0.0.1:8080/api/items` → **3 seeded rows** from PostgreSQL
- Network isolation: `nginx` failed to resolve `db` (`ISOLATED_OK_NGINX_CANNOT_RESOLVE_DB`) because `backend_net` has `internal: true`.

## Commands

```powershell
docker compose -f compose.yaml up -d --build
docker compose -f compose.yaml ps
curl.exe http://127.0.0.1:8080/api/health/ready
curl.exe http://127.0.0.1:8080/api/items
docker compose -f compose.yaml down -v
```
