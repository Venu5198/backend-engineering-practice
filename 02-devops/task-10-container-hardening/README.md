# Task 10: Container Hardening (Non-Root, Read-Only FS, Capabilities)

Harden a FastAPI container with an explicit non-root UID/GID (`10001:10001`), dropped Linux capabilities (`ALL`), `no-new-privileges:true`, and a read-only root filesystem with scoped writable `tmpfs` mounts.

## Files

- `main.py` — FastAPI app that appends hits to `/app/logs/requests.log` and writes `/tmp/status.txt`.
- `Dockerfile` — creates `appuser`/`appgroup` (`10001:10001`) with `/usr/sbin/nologin`, creates `/app/logs`, runs `USER 10001:10001`.
- `compose.yaml` — hardened runtime config (`read_only: true`, `cap_drop: [ALL]`, `security_opt: [no-new-privileges:true]`, `tmpfs` mounts with explicit ownership).

## Run & Verify

```powershell
docker build -t task10-hardened:latest .

# 1. Reproduce failure on read-only rootfs without tmpfs
docker run -d --name task10-ro-fail -p 8091:8000 --user 10001:10001 --read-only --cap-drop ALL --security-opt no-new-privileges:true task10-hardened:latest
Invoke-WebRequest -UseBasicParsing http://localhost:8091/   # HTTP 500: Read-only file system
docker logs --tail 8 task10-ro-fail
docker rm -f task10-ro-fail

# 2. Run hardened Compose stack with scoped tmpfs mounts
docker compose up -d
Invoke-WebRequest -UseBasicParsing http://localhost:8090/
Invoke-WebRequest -UseBasicParsing http://localhost:8090/health
docker compose exec -T api id
docker compose exec -T api cat /app/logs/requests.log
docker compose exec -T api sh -c "touch /root_write_test"   # fails: Read-only file system
docker compose down
```

## Measured Output

- **Without `tmpfs`**: `GET /` returned HTTP `500` → `OSError: [Errno 30] Read-only file system: '/app/logs/requests.log'`.
- **With hardened `compose.yaml`**:
  - `GET /` → `{"message":"Hardened non-root read-only FastAPI","uid":10001,"gid":10001,"log_file":"/app/logs/requests.log"}`
  - `GET /health` → `{"status":"healthy","uid":10001}`
  - `id` → `uid=10001(appuser) gid=10001(appgroup) groups=10001(appgroup)`
  - `/app/logs/requests.log` → `2026-12-24T16:03:03.779757+00:00 GET /`
  - `/tmp/status.txt` → `last_hit=2026-12-24T16:03:03.779757+00:00`
  - `touch /root_write_test` → `touch: cannot touch '/root_write_test': Read-only file system`
  - `docker inspect` → `User=10001:10001 ReadOnly=true CapDrop=[ALL] SecOpt=[no-new-privileges:true]`

## Fixing Permission Denied Errors Properly

1. **Do not revert to `root` or `chmod 777`.**
2. Match the numeric UID/GID on writable `tmpfs` mounts (`uid=10001,gid=10001,mode=0755`) so the non-root process owns the mount.
3. For named volumes on Linux hosts, initialize ownership in the image directory before first mount or run a one-shot init step rather than weakening runtime user privileges.
