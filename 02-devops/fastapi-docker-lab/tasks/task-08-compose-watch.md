# Task 8: Docker Compose Watch & Dev/Prod Target Separation

Fast development workflow using `compose.dev.yaml` (`sync` + `rebuild` rules) and multi-target `Dockerfile` (`dev` vs `prod`) to keep `pytest`, `httpx`, and `tests/` completely out of production images.

## Files

- [`../compose.dev.yaml`](../compose.dev.yaml) — Compose Watch rules (`sync` for `./app` & `./tests`, `rebuild` for `requirements*.txt`)
- [`../requirements-dev.txt`](../requirements-dev.txt) — dev/test dependencies (`pytest`, `httpx`)
- [`../tests/test_app.py`](../tests/test_app.py) — 5 FastAPI tests executed inside `dev` target
- [`../.dockerignore`](../.dockerignore) — allows `tests/` into build context for `dev` while `prod` only copies compiled `app/`
- [`../Dockerfile`](../Dockerfile) — separate `dev` and `prod` targets

## Measured Results

- `docker compose -f compose.dev.yaml config --quiet` → `COMPOSE_DEV_CONFIG_OK`
- `lab-api:t8-dev` (`259MB`): runs `python -m pytest -v` → **`5 passed, 1 warning in 0.76s`**
- `lab-api:t8-prod` (`271MB`, includes isolated `/opt/venv` + compiled Cython `.so`):
  - `/app` contains **only** `app/` (no `tests/`)
  - `python -c 'import pytest'` → **`PYTEST_ABSENT_OK`**

## Compose Watch vs Bind Mounts

| Aspect | Compose Watch (`sync` / `rebuild`) | Bind Mount (`-v`) |
|---|---|---|
| Dependency changes | Auto-rebuilds image (`rebuild`) | Requires manual rebuild |
| Ignore rules | Native `ignore:` list (`__pycache__/`, `*.pyc`) | Mounts everything including host junk |
| Host OS mismatch | Clean container ownership/sync | Slow I/O / permission friction on Windows/macOS |
| Best for | Daily containerized dev loop | Quick one-off config overrides (e.g., `nginx.conf`) |

## Commands

```powershell
docker compose -f compose.dev.yaml up --watch --build
docker build --target dev -t lab-api:t8-dev .
docker run --rm lab-api:t8-dev python -m pytest -v
docker build --target prod -t lab-api:t8-prod .
docker run --rm lab-api:t8-prod sh -c "ls -la /app; (python -c 'import pytest' 2>/dev/null && echo 'PYTEST_LEAKED') || echo 'PYTEST_ABSENT_OK'"
```
