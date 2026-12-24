# Task 05: User-Defined Docker Network & DNS Diagnostics

Connect an NGINX frontend and FastAPI backend on a user-defined bridge network, verify embedded DNS resolution and reverse proxying, and reproduce why the default `bridge` network fails hostname lookups.

## Files

- `backend/main.py` — FastAPI service exposing `/health` and `/api/message` (returns container hostname).
- `backend/Dockerfile` — optimized `python:3.12-slim` image with BuildKit pip cache and non-root user.
- `frontend/nginx.conf` — uses `resolver 127.0.0.11` and proxies `/api/` to `http://backend:8000`.
- `frontend/index.html` — static page that fetches `/api/message`.
- `frontend/Dockerfile` — custom `nginx:alpine` image.

## Run & Verify

```powershell
docker build -t task05-backend:latest ./backend
docker build -t task05-frontend:latest ./frontend
docker network create task05-net
docker run -d --name task05-backend --network task05-net --network-alias backend task05-backend:latest
docker run -d --name task05-frontend --network task05-net -p 8085:80 task05-frontend:latest

# DNS & direct connectivity inside user-defined network
docker exec task05-frontend nslookup task05-backend
docker exec task05-frontend wget -qO- http://task05-backend:8000/api/message

# End-to-end via NGINX reverse proxy
Invoke-WebRequest -UseBasicParsing http://localhost:8085/api/message
Invoke-WebRequest -UseBasicParsing http://localhost:8085/health

# Cleanup
docker rm -f task05-frontend task05-backend
docker network rm task05-net
```

## Measured Output

- **User-defined network (`task05-net`)**:
  - `nslookup task05-backend` queried `127.0.0.11:53` → resolved `task05-backend` to `172.20.0.2`.
  - `wget -qO- http://task05-backend:8000/api/message` → `{"service":"backend","message":"Hello from FastAPI over user-defined Docker network!","hostname":"31fd60f44317"}`.
  - After connecting with `--alias backend`: `GET http://localhost:8085/api/message` returned the same JSON via NGINX proxy.
- **Default bridge diagnostic**:
  - `nslookup task05-backend` from a container on default `bridge` queried `192.168.65.7:53` → `** server can't find task05-backend: NXDOMAIN`.

## Common Connection Issues Diagnosed

1. **No DNS on default `bridge`** — always attach communicating containers to a user-defined bridge network.
2. **Wrong target port** — containers talk on the app's container port (`8000`), not the host-published port (`8085`).
3. **Binding to `127.0.0.1`** — Uvicorn must bind `--host 0.0.0.0` or other containers get `Connection refused`.
4. **NGINX stale DNS cache** — use `resolver 127.0.0.11 valid=10s` with a `set $upstream` variable so NGINX re-resolves recreated containers.
