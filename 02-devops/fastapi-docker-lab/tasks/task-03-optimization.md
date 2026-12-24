# Task 3: Python FastAPI Image Optimization

Compares a naive Dockerfile against an optimized Dockerfile using `.dockerignore`, `python:3.12-slim`, dependency-first layer ordering, and BuildKit pip cache mounts.

## Files

- [`../Dockerfile.naive`](../Dockerfile.naive) + [`../Dockerfile.naive.dockerignore`](../Dockerfile.naive.dockerignore) — unoptimized baseline
- [`../Dockerfile.task3`](../Dockerfile.task3) — optimized Dockerfile with `--mount=type=cache,target=/root/.cache/pip`
- [`../.dockerignore`](../.dockerignore) — excludes tests, docs, NGINX, DB, caches, and `.git`

## Measured Results

| Metric | Naive (`lab-api:t3-naive`) | Optimized (`lab-api:t3-opt`) | Improvement |
|---|---:|---:|---:|
| Image size | `1.73GB` | `250MB` | **85.5% smaller** |
| Build context | `24.36kB` | `159B` (code rebuild `232B`) | **99.3% smaller** |
| Cold build | `60.31s` | `24.29s` | **2.5x faster** |
| Code-only rebuild | invalidates `pip install` | `8.17s` (`CACHED`) | **7.4x faster** |

## Commands

```powershell
docker build -f Dockerfile.naive -t lab-api:t3-naive .
docker build -f Dockerfile.task3 -t lab-api:t3-opt .
docker images --format "{{.Repository}}:{{.Tag}} -> {{.Size}}" | Select-String "lab-api:t3"
```
