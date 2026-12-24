# Task 10: Container Security Hardening

Hardens the compiled production FastAPI container (`Dockerfile` target `prod`) with a non-root user, read-only root filesystem, dropped Linux capabilities, `no-new-privileges`, and scoped writable `tmpfs` mounts.

## Files

- [`../compose.hardened.yaml`](../compose.hardened.yaml) — hardened Compose deployment
- [`../Dockerfile`](../Dockerfile) — creates non-root `appuser` (`10001:10001`) with `/usr/sbin/nologin`

## Permission Error Reproduced & Resolved

Running `--read-only` **without** writable `tmpfs` crashed on startup:

```text
FileNotFoundError: [Errno 2] No usable temporary directory found in ['/tmp', '/var/tmp', '/usr/tmp', '/app']
```

**Fix:** Mount scoped writable `tmpfs` volumes owned by the container's non-root UID/GID with `noexec,nosuid,nodev`:

```yaml
tmpfs:
  - /tmp:rw,noexec,nosuid,nodev,size=32m,uid=10001,gid=10001,mode=0700
  - /tmp/app-work:rw,noexec,nosuid,nodev,size=16m,uid=10001,gid=10001,mode=0700
```

## Measured Hardened Verification

- `docker inspect` flags:
  - `User=10001:10001`
  - `ReadonlyRootfs=true`
  - `CapDrop=[ALL]`
  - `SecurityOpt=[no-new-privileges:true]`
  - `Health=healthy`
- `GET /status/runtime`:
  - `is_non_root: true` (`appuser`, UID `10001`, GID `10001`)
  - `effective_caps: "0000000000000000"`
  - `readonly_root: true`
  - `writable_tmp: true`
  - `compiled_module: true`
- `POST /write-test`:
  - `root_fs_write`: `"blocked (OSError: Read-only file system)"`
  - `work_dir_write`: `"writable"`
- `POST /simulate/dependency?healthy=false` → `flag_persisted: true` (inside `/tmp/app-work`)

## Commands

```powershell
docker compose -f compose.hardened.yaml up -d --build
curl.exe http://127.0.0.1:8010/status/runtime
Invoke-RestMethod -Method Post http://127.0.0.1:8010/write-test
docker compose -f compose.hardened.yaml down
```
