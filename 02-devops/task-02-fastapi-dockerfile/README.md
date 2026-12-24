# Task 02: FastAPI Service & Core Dockerfile Instructions

Containerized FastAPI service with pinned dependencies, a `/health` endpoint, and annotated Dockerfile instructions.

## Files

- `main.py` — `/`, `/health`, and `/items/{item_id}`.
- `requirements.txt` — pinned `fastapi` and `uvicorn[standard]`.
- `Dockerfile` — demonstrates `FROM`, `ENV`, `WORKDIR`, `COPY`, `RUN`, `EXPOSE`, and exec-form `CMD`.
- `.dockerignore` — excludes caches, virtualenvs, `.git/`, and docs from build context.

## Key Dockerfile Instructions

| Instruction | Purpose |
|---|---|
| `FROM python:3.12-slim` | Base image (smaller Debian runtime than full `python:3.12`) |
| `ENV` | Sets `PYTHONDONTWRITEBYTECODE=1` and `PYTHONUNBUFFERED=1` |
| `WORKDIR /app` | Sets working directory (created if missing) |
| `COPY requirements.txt .` | Copied before code so layer cache survives code edits |
| `RUN pip install --no-cache-dir -r requirements.txt` | Installs deps in one layer without leaving wheel cache |
| `EXPOSE 8000` | Documents container port (does not publish to host) |
| `CMD ["uvicorn", ...]` | Exec form keeps Uvicorn as PID 1 so `SIGTERM` stops it cleanly |

## Run & Verify

```powershell
docker build -t task02-fastapi:latest .
docker run -d --name task02-api -p 8082:8000 task02-fastapi:latest
Invoke-WebRequest -UseBasicParsing http://localhost:8082/
Invoke-WebRequest -UseBasicParsing http://localhost:8082/health
Invoke-WebRequest -UseBasicParsing "http://localhost:8082/items/42?q=docker"
docker rm -f task02-api
```

## Measured Output

- Image size: `233,134,078` bytes (~`222.3 MiB`)
- Build context: `509 B` (thanks to `.dockerignore`)
- `GET /` → `{"message":"Hello from FastAPI in Docker","task":"02"}`
- `GET /health` → `{"status":"healthy"}`
- `GET /items/42?q=docker` → `{"item_id":42,"query":"docker"}`
- `GET /docs` → HTTP `200`
