# Payment API — Multi-Stage Dockerfile

Optimized two-stage build for [`02-backend-development/payment-api/main.py`](../../02-backend-development/payment-api/main.py) (original unchanged):
1. **`builder` (`python:3.14`):** installs dependencies into `/opt/venv`.
2. **`runtime` (`python:3.14-slim`):** copies only `/opt/venv` + `main.py`, creates `/app/logs`, and runs as non-root `appuser` (`uid=1000`).

## Build, Run & Test (Windows PowerShell)

Run from the repository root (`C:\practice\backend-engineering-practice`):

```powershell
# 1. Build
docker build -f "02-devops\docker-multi-stage\payment-api\Dockerfile" -t payment-api:multistage .

# 2. Compare against single-stage
docker images payment-api --format "table {{.Repository}}\t{{.Tag}}\t{{.ID}}\t{{.Size}}"

# 3. Run on host :8011
docker run -d --name payment-multi -p 8011:8000 payment-api:multistage

# 4. Test endpoints + verify non-root user
Invoke-RestMethod http://127.0.0.1:8011/
(Invoke-WebRequest http://127.0.0.1:8011/docs -UseBasicParsing).StatusCode
Invoke-RestMethod http://127.0.0.1:8011/logging-demo
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8011/payment -ContentType "application/json" -Body '{"customer_name":"Venu","phone":"9876543210","amount":1500,"simulate_failure":false}'
docker exec payment-multi id

# 5. Logs & cleanup
docker logs --tail 20 payment-multi
docker stop payment-multi
docker rm payment-multi
```

## Single-Stage vs Multi-Stage (Actual Results)

| Metric | Single-Stage | Multi-Stage |
|---|---:|---:|
| Base image | `python:3.14` | `python:3.14-slim` |
| Size | `1.64GB` | **`223MB`** (~86.4% smaller) |
| Runtime user | `root` (`uid=0`) | **`appuser` (`uid=1000`)** |
| History lines | `20` | `18` |
| Build complexity | Lower | Slightly higher (extra `builder` stage + `/app/logs` ownership) |

## Gotcha Handled

`payment-api/main.py` calls `os.makedirs("logs", exist_ok=True)` and opens `logs/payment.log`. Creating `/app/logs` and running `chown -R appuser:appuser /app` prevents `PermissionError` when running as non-root.
