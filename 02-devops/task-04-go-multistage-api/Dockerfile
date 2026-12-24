# Stage 1: Build static Go binary
FROM golang:1.23-alpine AS builder

WORKDIR /src
COPY go.mod ./
COPY main.go ./

# CGO_ENABLED=0 produces a fully static binary; -s -w strips debug symbols.
RUN CGO_ENABLED=0 GOOS=linux go build -trimpath -ldflags="-s -w" -o /out/server .

# Stage 2: Minimal runtime image (no shell, no package manager, no Go SDK)
FROM scratch

COPY --from=builder /out/server /server

# Numeric nobody UID/GID (scratch has no /etc/passwd)
USER 65534:65534

EXPOSE 8080
ENTRYPOINT ["/server"]
