# Task 09: Application Health Endpoint & Docker `HEALTHCHECK`

Add a `/health` endpoint and Docker `HEALTHCHECK` to a FastAPI service, simulate a broken dependency, inspect health status and failure logs, and verify why Docker does not restart unhealthy containers automatically.

## Files

- `main.py` — FastAPI service with `/`, `/health` (returns `503` when `/tmp/dependency_down` exists), `POST /simulate/down`, and `POST /simulate/up`.
- `Dockerfile` — defines `HEALTHCHECK --interval=5s --timeout=3s --start-period=5s --retries=2` using Python stdlib `urllib.request` (no `curl` needed).
- `requirements.txt` — pinned `fastapi` and `uvicorn[standard]`.

## Why `HEALTHCHECK` Does Not Restart an Unhealthy Container

In plain Docker Engine, `HEALTHCHECK` only **reports state** (`starting` → `healthy` → `unhealthy`) — it does not kill or restart the container. Restart policies (`--restart unless-stopped`) only react when the container's **main process exits**. An unhealthy app may have a transient downstream outage (restarting it could trigger a crash loop or drop in-flight work); **orchestrators** (Kubernetes liveness/readiness probes, Docker Swarm) or load balancers decide whether to drain traffic or replace the container.

## Run & Verify

```powershell
docker build -t task09-healthcheck:latest .
docker run -d --name task09-api -p 8089:8000 task09-healthcheck:latest
Start-Sleep -Seconds 8
docker inspect task09-api --format 'Status={{.State.Status}} Health={{.State.Health.Status}} RestartCount={{.RestartCount}}'

# Simulate broken dependency
Invoke-WebRequest -UseBasicParsing -Method POST http://localhost:8089/simulate/down
Start-Sleep -Seconds 14
docker inspect task09-api --format 'Status={{.State.Status}} Health={{.State.Health.Status}} RestartCount={{.RestartCount}} FailingStreak={{.State.Health.FailingStreak}}'
docker inspect task09-api --format '{{range .State.Health.Log}}Exit={{.ExitCode}} {{.Output}}{{end}}'

# Recover dependency
Invoke-WebRequest -UseBasicParsing -Method POST http://localhost:8089/simulate/up
Start-Sleep -Seconds 8
docker inspect task09-api --format 'Status={{.State.Status}} Health={{.State.Health.Status}} RestartCount={{.RestartCount}}'

docker rm -f task09-api
```

## Measured Output

- Initial: `Status=running Health=healthy RestartCount=0` (`GET /health` → `{"status":"healthy"}`).
- After `POST /simulate/down`: `Status=running Health=unhealthy RestartCount=0 FailingStreak=6`
  - Health probe log: `Exit=1 ... urllib.error.HTTPError: HTTP Error 503: Service Unavailable`.
  - Container stayed `running` with `RestartCount=0`.
- After `POST /simulate/up`: `Status=running Health=healthy RestartCount=0`.
