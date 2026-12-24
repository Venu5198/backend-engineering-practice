# Unified FastAPI Docker Lab (Tasks 1–10)

One shared Python FastAPI backend (`app/main.py` + `app/scoring.py`) used across all 10 Docker tasks, verified live on Docker Desktop `29.10.1` / Compose `v5.8.1`.

## All 10 Tasks & Verified Results

| Task | Guide | Stack / File | Measured Result |
|---:|---|---|---|
| 1 | [NGINX server](tasks/task-01-nginx.md) | `nginx/Dockerfile` | `73.6MB`, `/health` OK, port conflict & `nginx -t` reproduced |
| 2 | [FastAPI Dockerfile](tasks/task-02-dockerfile.md) | `Dockerfile.task2` | `250MB`, `11.10kB` context, `/`, `/health`, `/items` OK |
| 3 | [Image optimization](tasks/task-03-optimization.md) | `Dockerfile.naive` vs `Dockerfile.task3` | `1.73GB` → `250MB` (**85.5%**), context `24.36kB` → `159B`, rebuild `8.17s` |
| 4 | [Compiled multi-stage](tasks/task-04-multistage-compiled.md) | `Dockerfile.task4` + `setup.py` | Cython `.so` (`20.6ms` vs `57.9ms`, **2.8x faster**), `271MB`, `gcc=ABSENT`, UID `10001` |
| 5 | [User-defined network](tasks/task-05-networking.md) | `nginx/nginx.conf` | `127.0.0.11` DNS resolves `api`; default bridge fails; wrong port refused |
| 6 | [PostgreSQL volume & backup](tasks/task-06-postgres-volumes.md) | `db/init.sql` + `backups/sample_backup.sql` | 4 rows survived `rm -f`; `pg_dump` restored all 4 rows after `DROP TABLE` |
| 7 | [Compose full stack](tasks/task-07-compose-stack.md) | `compose.yaml` | Ordered healthy startup (`db` → `api` → `nginx`); `backend_net` isolated |
| 8 | [Compose Watch & targets](tasks/task-08-compose-watch.md) | `compose.dev.yaml` + `Dockerfile` | `dev` (`5 passed` pytest) vs `prod` (`PYTEST_ABSENT_OK`, no `tests/`) |
| 9 | [HEALTHCHECK behavior](tasks/task-09-healthcheck.md) | `Dockerfile` (`prod`) | `503` → `unhealthy`, `Streak=3`, `RestartCount=0` (no auto-restart) |
| 10 | [Container hardening](tasks/task-10-hardening.md) | `compose.hardened.yaml` | `10001:10001`, `ReadonlyRootfs=true`, `CapDrop=[ALL]`, scoped `tmpfs` |

## Shared Application Endpoints (`app/main.py`)

- `GET /` — metadata, `storage_mode` (`memory` or `postgres`), `compiled_module`
- `GET /health` — liveness probe (`200`)
- `GET /health/ready` — readiness probe (`200` or `503` on broken dependency / DB failure)
- `GET /items`, `POST /items`, `DELETE /items/{id}` — CRUD backed by PostgreSQL when `DATABASE_URL` is set, else memory
- `GET /compute?n=200000` — runs `app/scoring.py` (pure Python in dev, Cython `.so` in prod)
- `GET /status/runtime` — UID/GID, effective caps, read-only rootfs, writable tmpfs, compiled flag
- `POST /write-test` — proves `/app` is blocked and `WORK_DIR` is writable under hardening
- `POST /simulate/dependency?healthy=true|false` — toggles Task 9 outage simulation

## Quick Start

```powershell
# Full stack (Task 7): NGINX + Compiled FastAPI + PostgreSQL
docker compose -f compose.yaml up -d --build

# Dev Watch loop (Task 8)
docker compose -f compose.dev.yaml up --watch --build

# Hardened production API (Task 10)
docker compose -f compose.hardened.yaml up -d --build
```
