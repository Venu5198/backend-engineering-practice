# Payment API — Single-Stage Dockerfile

Wraps the existing [`02-backend-development/payment-api/main.py`](../../02-backend-development/payment-api/main.py) without modifying it.

## Build, Run & Test (Windows PowerShell)

Run from the repository root (`C:\practice\backend-engineering-practice`):

```powershell
# 1. Build (BuildKit automatically reads Dockerfile.dockerignore -> ~5.54 kB context)
docker build -f "02-devops\docker-single-stage\payment-api\Dockerfile" -t payment-api:single .

# 2. Check image size & layers
docker images payment-api:single
docker image history payment-api:single

# 3. Run (host :8010 avoids conflict with local containers on :8000-8005)
docker run -d --name payment-single -p 8010:8000 payment-api:single

# 4. Test endpoints
Invoke-RestMethod http://127.0.0.1:8010/
(Invoke-WebRequest http://127.0.0.1:8010/docs -UseBasicParsing).StatusCode
Invoke-RestMethod http://127.0.0.1:8010/logging-demo
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8010/payment -ContentType "application/json" -Body '{"customer_name":"Venu","phone":"9876543210","amount":1500,"simulate_failure":false}'

# 5. Inspect logs & clean up
docker logs --tail 20 payment-single
docker stop payment-single
docker rm payment-single
```

## Measured Output

- **Image size:** `1.64GB` (`python:3.14`, `20` history lines)
- **Runtime user:** `uid=0(root)`
- **Verified:** `GET /`, `GET /docs` (`200`), `GET /logging-demo`, `POST /payment` all succeeded; logs written under `/app/logs/`.
