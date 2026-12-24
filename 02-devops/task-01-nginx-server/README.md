# Task 01: NGINX Web Server in Docker

Build a custom NGINX container from `nginx:alpine`, access endpoints, inspect runtime state, and reproduce/fix common issues.

## Files

- `Dockerfile` — removes default config, copies `nginx.conf` and `html/`, runs `nginx -g "daemon off;"`.
- `nginx.conf` — serves static HTML, adds security headers, and exposes `/health`.
- `nginx.broken.conf` — deliberate bad directive used to test `nginx -t`.
- `html/index.html` — custom landing page.

## Run & Verify

```powershell
docker build -t task01-nginx:latest .
docker run -d --name task01-nginx -p 8081:80 task01-nginx:latest
Invoke-WebRequest -UseBasicParsing http://localhost:8081/
Invoke-WebRequest -UseBasicParsing http://localhost:8081/health
docker inspect task01-nginx --format 'Image={{.Config.Image}} IP={{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}} Status={{.State.Status}}'
docker exec task01-nginx nginx -t
docker logs --tail 5 task01-nginx
docker rm -f task01-nginx
```

## Measured Output

- Image size: `102,225,471` bytes (~`97.5 MiB`)
- `GET /` → `200`, `X-Served-By: task-01-nginx`, `X-Frame-Options: DENY`
- `GET /health` → `200` `{"status":"ok","service":"task-01-nginx"}`
- `GET /missing` → `404`
- Container IP: `172.17.0.2` (default `bridge`)
- `nginx -t` → `syntax is ok` / `test is successful`

## Common Issues Tested

1. **Port conflict** — running a second container on `-p 8081:80` failed with:
   `Bind for 0.0.0.0:8081 failed: port is already allocated`
   Fix: pick a free host port (e.g., `-p 8082:80`) or stop the conflicting container.
2. **Invalid config syntax** — mounting `nginx.broken.conf` and running `nginx -t` exited `1` with:
   `[emerg] 1#1: unknown directive "unknown_directive" in /etc/nginx/conf.d/default.conf:5`
   Fix: validate with `nginx -t` before restarting/deploying.
3. **Foreground mode** — without `daemon off;`, NGINX forks into the background and PID 1 exits immediately.
4. **Missing file / wrong root (404)** — confirm `root /usr/share/nginx/html;` matches the `COPY html/ /usr/share/nginx/html/` destination.
