"""Password hashing (Argon2id via pwdlib) and JWT helpers (PyJWT)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from typing import Any

import jwt
from pwdlib import PasswordHash

from shared.errors import UnauthorizedError

_password_hasher = PasswordHash.recommended()


def hash_password(plain_password: str) -> str:
    """Hash a plaintext password using Argon2id."""
    return _password_hasher.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a plaintext password against a stored Argon2id hash."""
    return _password_hasher.verify(plain_password, hashed_password)


def create_token(
    *,
    subject: str,
    role: str,
    token_type: str,
    secret_key: str,
    algorithm: str,
    expires_delta: timedelta,
    jti: str | None = None,
) -> tuple[str, str, int]:
    """Return (encoded_jwt, jti, expires_in_seconds)."""
    now = datetime.now(UTC)
    exp = now + expires_delta
    token_id = jti or uuid.uuid4().hex
    payload: dict[str, Any] = {
        "sub": subject,
        "role": role,
        "type": token_type,
        "jti": token_id,
        "iat": int(now.timestamp()),
        "exp": int(exp.timestamp()),
    }
    encoded = jwt.encode(payload, secret_key, algorithm=algorithm)
    return encoded, token_id, int(expires_delta.total_seconds())


def decode_token(
    token: str,
    *,
    secret_key: str,
    algorithm: str,
    expected_type: str,
) -> dict[str, Any]:
    """Decode and validate JWT signature, expiration, and token type."""
    try:
        payload = jwt.decode(token, secret_key, algorithms=[algorithm])
    except jwt.PyJWTError as exc:
        raise UnauthorizedError("Invalid or expired token.") from exc

    if payload.get("type") != expected_type:
        raise UnauthorizedError(f"Expected {expected_type} token.")
    if not payload.get("sub") or not payload.get("jti"):
        raise UnauthorizedError("Malformed token claims.")
    return payload
