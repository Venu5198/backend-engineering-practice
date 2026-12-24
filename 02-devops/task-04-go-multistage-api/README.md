# Task 04: Multi-Stage Compiled Go API

Build a zero-dependency Go HTTP API using separate `builder` (`golang:1.23-alpine`) and `scratch` runtime stages to produce a tiny, non-root, shell-less production image.

## Files

- `go.mod` — module definition (`go 1.23`).
- `main.go` — stdlib HTTP API exposing `/`, `/health`, and `/info` (reports runtime UID).
- `Dockerfile.single` — single-stage baseline keeping the full Go SDK in the runtime image.
- `Dockerfile` — multi-stage static build (`CGO_ENABLED=0`, `-trimpath -ldflags="-s -w"`) copied into `FROM scratch` running as numeric user `65534:65534`.
- `.dockerignore` — excludes docs, `.git/`, Dockerfiles, and local binaries.

## Measured Comparison

| Metric | Single-Stage (`Dockerfile.single`) | Multi-Stage (`Dockerfile`) | Difference |
|---|---:|---:|---|
| Image size | `479,412,770 B` (~`457.2 MiB`) | `7,527,230 B` (~`7.18 MiB`) | **98.4% smaller** |
| Base runtime | `golang:1.23-alpine` | `scratch` | No OS, no shell, no Go toolchain |
| Runtime user | `root` (`uid=0`) | `65534:65534` | Non-root |
| `/bin/sh` present | Yes | No (`exit 127`) | Reduced attack surface |

## Run & Verify

```powershell
docker build -f Dockerfile.single -t task04-go:single .
docker build -f Dockerfile -t task04-go:multistage .
docker run -d --name task04-go -p 8084:8080 task04-go:multistage
Invoke-WebRequest -UseBasicParsing http://localhost:8084/
Invoke-WebRequest -UseBasicParsing http://localhost:8084/health
Invoke-WebRequest -UseBasicParsing http://localhost:8084/info
docker exec task04-go /bin/sh   # fails with exit 127: no shell in scratch
docker rm -f task04-go
```

## Measured Runtime Output

- `GET /` → `{"message":"Hello from multi-stage Go API","task":"04"}`
- `GET /health` → `{"status":"healthy"}`
- `GET /info` → `{"arch":"amd64","go_version":"go1.23.12","os":"linux","uid":65534}`
- `docker exec task04-go /bin/sh` → `stat /bin/sh: no such file or directory` (exit code `127`)
