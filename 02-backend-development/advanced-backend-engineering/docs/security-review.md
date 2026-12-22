# Security Review (Local Dev Platform)

## Implemented Controls

- **Password hashing:** Argon2id via `pwdlib[argon2]` (salted, memory-hard; plaintext never stored or logged).
- **JWT authentication:** Signed tokens with `sub`, `role`, `type` (`access` vs `refresh`), `jti`, `iat`, `exp`. Type mismatch is rejected (`401`).
- **Refresh token rotation & revocation:** Stored in Redis under `auth:refresh:{jti}` with TTL; rotating deletes the old `jti` immediately so replay fails (`401`).
- **RBAC:** `require_role("admin")` on `GET /api/v1/users` and `require_admin` on `PATCH /api/v1/orders/{id}/status`; order ownership enforced for customers (`403`).
- **Rate limiting:** Atomic Redis fixed-window counter on `POST /api/v1/auth/login` and `product-service` endpoints (`429`).
- **SQL injection prevention:** SQLAlchemy 2.x parameterized queries only (zero string-interpolated SQL).
- **Secret hygiene:** `.env` ignored by `.gitignore`; `.env.example` contains placeholders only; `docker-compose.yml` fails fast if required secrets are missing.
- **Container hardening:** All 3 FastAPI images run as non-root `appuser`, use `.dockerignore`, and mount configs read-only (`:ro`).
- **HTTP timeouts & error envelopes:** Explicit `httpx.Timeout(5.0)` on inter-service calls; unexpected exceptions log tracebacks server-side and return generic JSON error payloads to clients.

## Known Dev-Only Gaps (Fix Before Any Real Production Deployment)

1. **Self-assigned `admin` role on `/api/v1/auth/register`:** Enabled only to simplify local RBAC and E2E testing. Production must hardcode `role="customer"` on public signup and promote admins via a protected CLI/admin endpoint.
2. **HTTPS/TLS termination:** Local stack serves plain HTTP on `127.0.0.1`. Place behind a reverse proxy (Caddy/Nginx) with TLS in production.
3. **CORS policy:** Not opened globally; add an explicit origin allowlist if a browser frontend connects.
4. **Refresh token reuse detection:** Current code revokes the old `jti`. Production can additionally revoke *all* sessions for a user if a revoked `jti` is replayed.
5. **Service-to-service auth:** `product-service` reserve/restore endpoints are intended for internal network calls (`order-service -> product-service`). In production, protect them with an internal service token or restrict exposure so they are not published on host ports.
6. **Secret rotation:** Move from `.env` to a dedicated secret store / orchestrator secrets.
