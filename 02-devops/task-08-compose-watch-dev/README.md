# Task 08: Docker Compose Watch & Dev vs Prod Targets

Set up a fast development workflow using Docker Compose Watch (`sync` and `rebuild` rules) with separate `dev` and `prod` build targets so test/dev tools never ship in production images.

## Files

- `compose.yaml` — builds `target: dev` and defines `develop.watch` rules (`sync` `./app`, `rebuild` on `requirements.txt` / `requirements-dev.txt`).
- `Dockerfile` — shared `base` stage branching into:
  - `dev`: installs `requirements-dev.txt` (`pytest`, `httpx`), copies `tests/`, runs `uvicorn --reload`.
  - `prod`: installs runtime `requirements.txt` only, excludes `tests/`, runs as non-root `app`.
- `app/main.py` — FastAPI app exposing `/` and `/health`.
- `tests/test_app.py` — `pytest` tests using `TestClient`.

## Compose Watch vs Bind Mounts

| Aspect | `docker compose watch` | Bind Mount (`volumes: ./app:/app`) |
|---|---|---|
| Host → container sync | Selective one-way copy (`sync`) | Live shared filesystem |
| Dependency changes | Auto `rebuild` when `requirements*.txt` changes | Manual rebuild required |
| Ignore rules | Native `ignore:` list (e.g. `__pycache__/`) | Mirrors host clutter into container |
| Windows/macOS I/O | Fast (no cross-VM mount overhead per read) | Slower on large trees |
| File safety | Keeps image self-contained | Container can overwrite host files |

## Run & Verify

```powershell
# Start dev workflow with Compose Watch
docker compose up --watch

# Build and compare dev vs prod targets
docker compose config --quiet
docker build --target dev -t task08-api:dev .
docker build --target prod -t task08-api:prod .
docker run --rm task08-api:dev python -m pytest -v
docker run --rm task08-api:prod python -c "import importlib.util, os; print('has_pytest=', importlib.util.find_spec('pytest') is not None, 'has_tests_dir=', os.path.exists('/app/tests'))"
docker run --rm task08-api:prod id

# Test prod runtime
docker run -d --name task08-prod -p 8088:8000 task08-api:prod
Invoke-WebRequest -UseBasicParsing http://localhost:8088/
Invoke-WebRequest -UseBasicParsing http://localhost:8088/health
docker rm -f task08-prod
```

## Measured Output

- `docker compose config --quiet` → exit `0`.
- `dev` image: `241,622,803 B` (~`230.4 MiB`) — `python -m pytest -v` → **2 passed** (`test_health`, `test_root`) in `1.71s`.
- `prod` image: `233,215,922 B` (~`222.4 MiB`, **~8.0 MiB smaller**):
  - `has_pytest= False has_tests_dir= False`
  - `uid=100(app) gid=101(app) groups=101(app)`
  - `GET /` → `{"message":"Hello from Compose Watch dev workflow","env":"production","version":"1.0.0"}`
  - `GET /health` → `{"status":"healthy"}`
