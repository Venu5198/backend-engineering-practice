# Task 4: Multi-Stage Compiled FastAPI Image

Compiles `app/scoring.py` to a native C extension (`.so`) using Cython in a `builder` stage, then copies only the virtual environment and compiled application into a clean `python:3.12-slim` non-root `runtime` stage with zero compilers (`gcc=ABSENT`).

## Files

- [`../setup.py`](../setup.py) — Cython build configuration for `app.scoring`
- [`../Dockerfile.task4`](../Dockerfile.task4) — separate `builder` and `runtime` stages

## Measured Results

| Metric | Pure Python (`lab-api:t3-opt`) | Compiled Multi-Stage (`lab-api:t4`) |
|---|---|---|
| Image size | `250MB` | `271MB` (vs `1.73GB` naive, **84.3% smaller**) |
| `scoring` module | `scoring.py` (`compiled: false`) | `scoring.cpython-312-x86_64-linux-gnu.so` (`compiled: true`) |
| `/compute?n=200000` | `57.932 ms` (checksum `9600239`) | **`20.633 ms` (2.8x faster)** (checksum `9600239`) |
| Compiler (`gcc`) in runtime | Absent | **Absent** (`gcc=ABSENT`) |
| Runtime user | `root (0)` | **`appuser (10001:10001)`** |
| Effective capabilities | Default root | `0000000000000000` |

## Commands

```powershell
docker build -f Dockerfile.task4 -t lab-api:t4 .
docker run -d --name lab-api-t4 -p 8004:8000 lab-api:t4
curl.exe "http://127.0.0.1:8004/compute?n=200000"
curl.exe http://127.0.0.1:8004/status/runtime
docker exec lab-api-t4 sh -c "which gcc || echo 'gcc=ABSENT'; ls -la /app/app; id"
docker rm -f lab-api-t4
```
