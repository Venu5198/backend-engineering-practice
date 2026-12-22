"""Authentication, JWT rotation/revocation, rate limiting, and user profile logic."""

from __future__ import annotations

from datetime import timedelta

from redis.asyncio import Redis
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import Settings
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.user import TokenResponse
from shared.errors import ConflictError, RateLimitError, UnauthorizedError
from shared.redis_helpers import check_rate_limit
from shared.security import create_token, decode_token, hash_password, verify_password


class AuthService:
    def __init__(
        self,
        session: AsyncSession,
        redis: Redis | None,
        settings: Settings,
    ) -> None:
        self._session = session
        self._repo = UserRepository(session)
        self._redis = redis
        self._settings = settings

    def _refresh_key(self, jti: str) -> str:
        return f"auth:refresh:{jti}"

    async def _store_refresh_jti(self, jti: str, user_id: int) -> None:
        if self._redis is None:
            return
        ttl_seconds = self._settings.refresh_token_expire_days * 86400
        await self._redis.set(self._refresh_key(jti), str(user_id), ex=ttl_seconds)

    async def _issue_token_pair(self, user: User) -> TokenResponse:
        access_token, _, expires_in = create_token(
            subject=str(user.id),
            role=user.role,
            token_type="access",
            secret_key=self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
            expires_delta=timedelta(minutes=self._settings.access_token_expire_minutes),
        )
        refresh_token, refresh_jti, _ = create_token(
            subject=str(user.id),
            role=user.role,
            token_type="refresh",
            secret_key=self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
            expires_delta=timedelta(days=self._settings.refresh_token_expire_days),
        )
        await self._store_refresh_jti(refresh_jti, user.id)
        return TokenResponse(
            access_token=access_token,
            refresh_token=refresh_token,
            expires_in=expires_in,
        )

    async def register(
        self, *, email: str, full_name: str, password: str, role: str = "customer"
    ) -> User:
        existing = await self._repo.get_by_email(email)
        if existing is not None:
            raise ConflictError("An account with this email already exists.")

        password_hash = hash_password(password)
        try:
            user = await self._repo.create(
                email=email,
                full_name=full_name,
                password_hash=password_hash,
                role=role,
            )
            await self._session.commit()
        except IntegrityError as exc:
            await self._session.rollback()
            raise ConflictError("An account with this email already exists.") from exc
        return user

    async def login(self, *, email: str, password: str, client_ip: str) -> TokenResponse:
        allowed, _ = await check_rate_limit(
            self._redis,
            bucket=f"login:{client_ip}:{email.lower()}",
            limit=self._settings.login_rate_limit,
            window_seconds=self._settings.login_rate_window_seconds,
        )
        if not allowed:
            raise RateLimitError("Too many login attempts. Try again in a minute.")

        user = await self._repo.get_by_email(email)
        if user is None or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid email or password.")
        if not user.is_active:
            raise UnauthorizedError("User account is disabled.")

        return await self._issue_token_pair(user)

    async def refresh(self, *, refresh_token: str) -> TokenResponse:
        payload = decode_token(
            refresh_token,
            secret_key=self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
            expected_type="refresh",
        )
        jti = str(payload["jti"])
        user_id = int(payload["sub"])

        if self._redis is not None:
            stored = await self._redis.get(self._refresh_key(jti))
            if stored is None:
                raise UnauthorizedError("Refresh token has been revoked or expired.")
            # Rotate refresh token: revoke the used jti before issuing a new pair.
            await self._redis.delete(self._refresh_key(jti))

        user = await self._repo.get_by_id(user_id)
        if user is None or not user.is_active:
            raise UnauthorizedError("User no longer exists or is inactive.")
        return await self._issue_token_pair(user)

    async def logout(self, *, refresh_token: str) -> None:
        payload = decode_token(
            refresh_token,
            secret_key=self._settings.jwt_secret_key,
            algorithm=self._settings.jwt_algorithm,
            expected_type="refresh",
        )
        if self._redis is not None:
            await self._redis.delete(self._refresh_key(str(payload["jti"])))

    async def update_profile(self, *, user: User, full_name: str) -> User:
        updated = await self._repo.update_full_name(user, full_name)
        await self._session.commit()
        return updated

    async def list_users(self, *, limit: int = 50, offset: int = 0) -> list[User]:
        return await self._repo.list_all(limit=limit, offset=offset)
