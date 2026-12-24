# Docker Single-Stage vs Multi-Stage Labs

Hands-on DevOps labs built locally on Windows 11 (PowerShell) with Docker Desktop `29.10.1`.

## Actual Measured Image Size Comparison

| Project | Single-Stage | Multi-Stage | Saved | Runtime User | Layers (History Lines) |
|---|---:|---:|---:|---|---|
| **Payment API** (`FastAPI`) | `1.64 GB` (`python:3.14`) | `223 MB` (`python:3.14-slim`) | **~1.42 GB (86.4%)** | `root` → `appuser (1000)` | `20` → `18` |
| **Java Calculator** (`JDK/JRE 21`) | `724 MB` (`21-jdk`) | `295 MB` (`21-jre-alpine`) | **429 MB (59.3%)** | `root` → `appuser (100)` | `33` → `18` |

## Projects

- [`docker-single-stage/payment-api/`](docker-single-stage/payment-api/README.md) — Single-stage Dockerfile for existing `02-backend-development/payment-api/main.py` (original untouched).
- [`docker-multi-stage/payment-api/`](docker-multi-stage/payment-api/README.md) — Multi-stage builder → slim non-root runtime image for `payment-api`.
- [`docker-java-calculator/`](docker-java-calculator/README.md) — Java CLI Calculator (`+`, `-`, `*`, `/`, divide-by-zero check) with single-stage JDK and multi-stage Alpine JRE Dockerfiles.

## Key Interview Takeaways

- **Single-stage vs multi-stage:** Multi-stage keeps compilers/SDKs (`pip` build tools, `javac`) inside the `builder` stage and copies only runtime artifacts (`COPY --from=builder`) into a smaller, safer runtime image.
- **JDK vs JRE:** `javac` (JDK) compiles `.java` → `.class`; `java` (JRE) executes `.class` bytecode. Production containers only need JRE.
- **`.dockerignore` / `Dockerfile.dockerignore`:** Keeps the Docker build context tiny (`5.54 kB` for `payment-api` instead of sending the whole repo + `venv/` + `.git/`).
- **Non-root containers:** Always create an unprivileged user (`USER appuser`) and grant ownership to writable paths (`/app/logs` for `payment-api`).
- **Port note:** Host ports `8010` and `8011` were used during testing because `8000–8005` were already held by another local container.

## 10-Task Docker Labs (FastAPI + Go + NGINX + PostgreSQL)

| Task | Directory | Stack | Key Result |
|---|---|---|---|
| 01 | [`task-01-nginx-server/`](task-01-nginx-server/README.md) | NGINX (`nginx:alpine`) | `97.5 MiB`, `/health` OK, port conflict & `nginx -t` verified |
| 02 | [`task-02-fastapi-dockerfile/`](task-02-fastapi-dockerfile/README.md) | FastAPI (`python:3.12-slim`) | `222.3 MiB`, `509 B` context, exec-form `CMD` |
| 03 | [`task-03-python-image-optimization/`](task-03-python-image-optimization/README.md) | FastAPI + BuildKit | Context `5.25 MB` → `352 B` (99.99%), image `266.0` → `222.4 MiB`, cached rebuild `17.36s` |
| 04 | [`task-04-go-multistage-api/`](task-04-go-multistage-api/README.md) | Go 1.23 → `scratch` | `457.2 MiB` → `7.18 MiB` (**98.4% smaller**), UID `65534`, no shell |
| 05 | [`task-05-docker-networking/`](task-05-docker-networking/README.md) | NGINX + FastAPI | `127.0.0.11` DNS works on user-defined bridge; `NXDOMAIN` on default bridge |
| 06 | [`task-06-postgres-volumes-backup/`](task-06-postgres-volumes-backup/README.md) | PostgreSQL 17 | Volume persisted across `rm -f`; `pg_dump` restored 3 rows after `DROP TABLE` |
| 07 | [`task-07-compose-full-stack/`](task-07-compose-full-stack/README.md) | NGINX + FastAPI + Postgres | Ordered startup (`db` → `api` → `nginx` healthy), internal DB network |
| 08 | [`task-08-compose-watch-dev/`](task-08-compose-watch-dev/README.md) | FastAPI + Compose Watch | `dev` (`2 passed` pytest) vs `prod` (no `pytest`/`tests/`, non-root, `-8.0 MiB`) |
| 09 | [`task-09-healthcheck-restart/`](task-09-healthcheck-restart/README.md) | FastAPI + `HEALTHCHECK` | Simulated `503` → `unhealthy`, `RestartCount=0` (proves no auto-restart) |
| 10 | [`task-10-container-hardening/`](task-10-container-hardening/README.md) | Hardened FastAPI | `10001:10001`, `read_only`, `cap_drop: ALL`, `no-new-privileges`, scoped `tmpfs` |
