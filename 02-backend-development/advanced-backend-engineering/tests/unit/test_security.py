"""Unit tests for Argon2id password hashing and JWT token helpers."""

from __future__ import annotations

from datetime import timedelta

import pytest

from shared.errors import UnauthorizedError
from shared.security import create_token, decode_token, hash_password, verify_password

SECRET = "unit-test-secret-key-at-least-32-chars-long"
ALG = "HS256"


def test_password_hash_and_verify() -> None:
    hashed = hash_password("StrongPass123!")
    assert hashed != "StrongPass123!"
    assert verify_password("StrongPass123!", hashed) is True
    assert verify_password("WrongPass123!", hashed) is False


def test_access_token_round_trip() -> None:
    token, jti, expires_in = create_token(
        subject="42",
        role="admin",
        token_type="access",
        secret_key=SECRET,
        algorithm=ALG,
        expires_delta=timedelta(minutes=15),
    )
    assert expires_in == 900
    payload = decode_token(token, secret_key=SECRET, algorithm=ALG, expected_type="access")
    assert payload["sub"] == "42"
    assert payload["role"] == "admin"
    assert payload["jti"] == jti


def test_wrong_token_type_rejected() -> None:
    refresh_token, _, _ = create_token(
        subject="42",
        role="customer",
        token_type="refresh",
        secret_key=SECRET,
        algorithm=ALG,
        expires_delta=timedelta(days=1),
    )
    with pytest.raises(UnauthorizedError):
        decode_token(refresh_token, secret_key=SECRET, algorithm=ALG, expected_type="access")


def test_expired_token_rejected() -> None:
    token, _, _ = create_token(
        subject="42",
        role="customer",
        token_type="access",
        secret_key=SECRET,
        algorithm=ALG,
        expires_delta=timedelta(seconds=-5),
    )
    with pytest.raises(UnauthorizedError):
        decode_token(token, secret_key=SECRET, algorithm=ALG, expected_type="access")
