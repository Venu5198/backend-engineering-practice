# Task 9: Application Health Endpoint, `HEALTHCHECK` & Why Unhealthy ≠ Auto-Restart

Uses `/health/ready` in the shared FastAPI app (`Dockerfile` target `prod`) with a `HEALTHCHECK` instruction (`--interval=5s --timeout=3s --start-period=5s --retries=3`) and simulates a broken dependency without crashing the process.

## Measured Results

| Phase | Endpoint Result | Container State | Health | FailingStreak | RestartCount |
|---|---|---|---|---:|---:|
| Normal | `/health/ready` → `200` | `running` | `healthy` | `0` | `0` |
| Broken dependency | `/health/ready` → `503` | `running` | **`unhealthy`** | **`3`** | **`0`** |
| Recovered | `/health/ready` → `200` | `running` | `healthy` | `0` | `0` |

## Why Docker Does Not Auto-Restart an `unhealthy` Container

- `restart` policies (`always`, `unless-stopped`, `on-failure`) only trigger when the container's **PID 1 process exits**.
- `HEALTHCHECK` is strictly a **reporting mechanism**: it marks the container `unhealthy` so an orchestrator (Kubernetes liveness/readiness probes, Docker Swarm, ECS, or an external watchdog) can stop routing traffic or replace the instance.
- Blindly restarting on a broken *external* dependency (like PostgreSQL outage) causes restart storms without fixing the root cause.

## Commands

```powershell
docker run -d --name lab-api-t9 -p 8009:8000 lab-api:t8-prod
docker inspect lab-api-t9 --format "Status={{.State.Status}} Health={{.State.Health.Status}} Streak={{.State.Health.FailingStreak}} RestartCount={{.RestartCount}}"
Invoke-RestMethod -Method Post "http://127.0.0.1:8009/simulate/dependency?healthy=false"
# Wait ~15s (3 retries x 5s)
docker inspect lab-api-t9 --format "Status={{.State.Status}} Health={{.State.Health.Status}} Streak={{.State.Health.FailingStreak}} RestartCount={{.RestartCount}}"
Invoke-RestMethod -Method Post "http://127.0.0.1:8009/simulate/dependency?healthy=true"
docker rm -f lab-api-t9
```
