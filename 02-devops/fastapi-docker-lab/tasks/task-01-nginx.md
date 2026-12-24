# Task 1: NGINX Web Server with Docker

Real NGINX web server serving the shared frontend for the unified FastAPI Docker Lab (`nginx/html/index.html`).

## Files

- [`../nginx/Dockerfile`](../nginx/Dockerfile) — based on `nginx:1.27-alpine` with `HEALTHCHECK`
- [`../nginx/nginx.standalone.conf`](../nginx/nginx.standalone.conf) — static site + `/health` endpoint
- [`../nginx/nginx.broken.conf`](../nginx/nginx.broken.conf) — intentional missing semicolon for `nginx -t` troubleshooting
- [`../nginx/html/index.html`](../nginx/html/index.html) — frontend UI reused in Tasks 1, 5, and 7

## Measured Results

- Image size: `73.6MB` (`lab-nginx:t1`)
- `GET /` → `200`
- `GET /health` → `200` (`healthy`)
- `docker inspect`: `IP=172.17.0.2`, `80/tcp -> 0.0.0.0:8081`
- `nginx -t` (valid): `syntax is ok`, `test is successful`

## Common Issues Reproduced & Solved

1. **Port already allocated**
   - Error: `Bind for 0.0.0.0:8081 failed: port is already allocated`
   - Fix: stop/remove the existing container (`docker rm -f <name>`) or publish a free host port (`-p 8082:80`).
2. **Broken NGINX config syntax**
   - Error: `nginx: [emerg] invalid parameter "server_name" in /etc/nginx/conf.d/default.conf:4`
   - Cause: missing semicolon after `listen 80`.
   - Fix: validate configs before reload with `docker exec <container> nginx -t`.

## Commands

```powershell
docker build -t lab-nginx:t1 ./nginx
docker run -d --name lab-nginx-t1 -p 8081:80 lab-nginx:t1
curl.exe http://127.0.0.1:8081/health
docker inspect lab-nginx-t1 --format "IP={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} State={{.State.Status}}"
docker exec lab-nginx-t1 nginx -t
docker rm -f lab-nginx-t1
```
