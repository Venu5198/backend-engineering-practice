# Task 5: User-Defined Docker Networking & DNS

Connects the NGINX frontend (`nginx/nginx.conf` + `nginx/html/index.html`) to the compiled FastAPI backend (`lab-api:t4`) over a user-defined bridge network (`lab-app-net`).

## Files

- [`../nginx/nginx.conf`](../nginx/nginx.conf) — proxies `/api/` to `http://api:8000/`
- [`../nginx/html/index.html`](../nginx/html/index.html) — interactive UI calling `/api/`, `/api/status/runtime`, and `/api/items`

## Measured Results

- Embedded Docker DNS inside `lab-app-net`: `nameserver 127.0.0.11`
- `getent hosts api` → `172.20.0.2        api  api`
- `GET http://127.0.0.1:8085/api/` → `200` (`hostname: "b0ac2e619181"`, `compiled_module: true`)
- `GET http://127.0.0.1:8085/api/items` → `200` (`count: 2`)
- `wget http://api:8000/health` → `{"status":"ok"}`

## Common Connection Issues Diagnosed

1. **Default bridge has no container DNS**
   - Test: `getent hosts api` inside a container on default `bridge` → failed (`DNS_LOOKUP_FAILED_ON_DEFAULT_BRIDGE`).
   - Fix: attach both containers to a user-defined bridge network (`docker network create lab-app-net`).
2. **Wrong container port**
   - Test: `wget http://api:8001/health` → `wget: can't connect to remote host (172.20.0.2): Connection refused`.
   - Fix: container-to-container calls always use the *container* port (`8000`), not the host-published port.

## Commands

```powershell
docker network create lab-app-net
docker run -d --name lab-net-api --network lab-app-net --network-alias api lab-api:t4
docker run -d --name lab-net-web --network lab-app-net -p 8085:80 `
  -v "${PWD}/nginx/nginx.conf:/etc/nginx/conf.d/default.conf:ro" `
  -v "${PWD}/nginx/html:/usr/share/nginx/html:ro" nginx:1.27-alpine
curl.exe http://127.0.0.1:8085/api/
docker exec lab-net-web getent hosts api
docker rm -f lab-net-web lab-net-api
docker network rm lab-app-net
```
