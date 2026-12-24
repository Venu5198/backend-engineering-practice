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

## Unified FastAPI Docker Lab (All 10 Tasks)

- [`fastapi-docker-lab/`](fastapi-docker-lab/README.md) — One shared FastAPI backend (`app/main.py` + Cython-compiled `app/scoring.py`) used across all 10 Docker tasks (NGINX, Dockerfile, BuildKit optimization, compiled multi-stage, user-defined networking, PostgreSQL volumes & backups, full-stack Compose, Compose Watch dev/prod targets, `HEALTHCHECK`, and container hardening).
