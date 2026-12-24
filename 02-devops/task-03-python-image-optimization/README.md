# Task 03: Python FastAPI Image Optimization

Compare an unoptimized baseline Dockerfile against an optimized Dockerfile using `.dockerignore`, cache-friendly layer ordering, and BuildKit pip cache mounts.

## Files

- `main.py` — FastAPI service exposing `/` and `/health`.
- `requirements.txt` — pinned `fastapi` and `uvicorn[standard]`.
- `Dockerfile.naive` — copies entire build context (including `bloat/big.bin`) before `pip install`.
- `Dockerfile.naive.dockerignore` — overrides `.dockerignore` so the naive build genuinely includes the 5 MB dummy file.
- `Dockerfile` — optimized with `# syntax=docker/dockerfile:1`, `COPY requirements.txt .` first, `--mount=type=cache,target=/root/.cache/pip`, and non-root user `app`.
- `.dockerignore` — excludes `bloat/`, caches, virtualenvs, `.git/`, docs, and Dockerfiles.

## Measured Comparison

| Metric | Naive (`Dockerfile.naive`) | Optimized (`Dockerfile`) | Difference |
|---|---:|---:|---|
| Build context | `5.25 MB` | `352 B` (source-edit rebuild) | **99.99% smaller** |
| Image size | `278,867,441 B` (~`266.0 MiB`) | `233,211,598 B` (~`222.4 MiB`) | **~43.6 MiB smaller (16.4%)** |
| `pip install` layer on code edit | Re-runs every edit | `CACHED` | Skipped completely |
| Cold build time | `32.01 s` | `75.08 s`* | Includes one-time BuildKit frontend pull & cache population |
| Rebuild after `main.py` edit | Full reinstall | `17.36 s` | Deps layer cached |
| Runtime user | `root` | `uid=100(app) gid=101(app)` | Non-root |

\*First run of `# syntax=docker/dockerfile:1` pulled the BuildKit frontend image and populated `/root/.cache/pip` mount; subsequent rebuilds reuse both.

## Run & Verify

```powershell
# Optional: recreate the ignored 5 MB dummy bloat file
python -c "import os; os.makedirs('bloat', exist_ok=True); open('bloat/big.bin','wb').write(b'\0'*5*1024*1024)"

$env:DOCKER_BUILDKIT = "1"
docker build -f Dockerfile.naive -t task03-api:naive .
docker build -f Dockerfile -t task03-api:optimized .
docker run -d --name task03-api -p 8083:8000 task03-api:optimized
Invoke-WebRequest -UseBasicParsing http://localhost:8083/health
docker exec task03-api id
docker rm -f task03-api
```

## Measured Runtime Output

- `GET /health` → `{"status":"healthy"}`
- `GET /` → `{"message":"Optimized FastAPI image","task":"03"}`
- `docker exec task03-api id` → `uid=100(app) gid=101(app) groups=101(app)`
- Tip: placing `RUN addgroup ... && adduser ...` *before* `COPY main.py .` prevents re-running user creation on code edits.
