# Task 2: FastAPI Service & Dockerfile

Single shared FastAPI backend (`app/main.py` + `app/scoring.py`) used across all 10 Docker tasks.

## Files

- [`../app/main.py`](../app/main.py) — FastAPI API (`/`, `/health`, `/health/ready`, `/items`, `/compute`, `/status/runtime`, `/write-test`, `/simulate/dependency`)
- [`../app/scoring.py`](../app/scoring.py) — pure Python in dev, compiled to native `.so` via Cython in Task 4
- [`../requirements.txt`](../requirements.txt) — pinned runtime dependencies
- [`../Dockerfile.task2`](../Dockerfile.task2) — annotated beginner Dockerfile
- [`../.dockerignore`](../.dockerignore) — excludes `.git`, caches, tests, docs, NGINX, and DB files

## Measured Results

- Build context: `11.10kB`
- Image size: `250MB` (`lab-api:t2`, `python:3.12-slim`)
- `GET /` → `200` (`storage_mode: "memory"`, `compiled_module: false`)
- `GET /health` → `200` (`{"status":"ok"}`)
- `GET /items` → `200` (`count: 2`)

## Key Dockerfile Instructions

| Instruction | Purpose |
|---|---|
| `FROM` | Selects base image (`python:3.12-slim` avoids compiler bloat) |
| `ENV` | Sets `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1` for clean logs |
| `WORKDIR` | Creates and sets active working directory (`/app`) |
| `COPY` | Copies `requirements.txt` before `app/` for better layer caching |
| `RUN` | Executes build-time commands (`pip install --no-cache-dir`) |
| `EXPOSE` | Documents listening port (`8000`); does not publish it to host |
| `CMD` | Exec-form startup command so `uvicorn` receives `SIGTERM` directly as PID 1 |

## Commands

```powershell
docker build -f Dockerfile.task2 -t lab-api:t2 .
docker run -d --name lab-api-t2 -p 8001:8000 lab-api:t2
curl.exe http://127.0.0.1:8001/health
docker rm -f lab-api-t2
```
