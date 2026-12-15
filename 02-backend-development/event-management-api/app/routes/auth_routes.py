import jwt
from fastapi import APIRouter, HTTPException, status
from datetime import datetime, timedelta, timezone

from app.config import REFRESH_TOKEN_EXPIRE_DAYS
from app.schemas.user_schema import UserRegister, UserResponse
from app.schemas.auth_schema import LoginRequest, TokenResponse
from app.services.auth_service import register_user, authenticate_user
from app.services.token_service import (
    create_access_token,
    create_refresh_token,
)
from app.storage.token_storage import save_refresh_token

from app.schemas.token_schema import RefreshTokenRequest
from app.services.token_service import decode_refresh_token
from app.storage.token_storage import (
    get_refresh_token,
    revoke_refresh_token,
)

router = APIRouter(
    prefix="/api/v1/auth",
    tags=["Authentication"]
)


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED
)
async def register(user_data: UserRegister):
    user = await register_user(user_data.model_dump())

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Email already registered"
        )

    return {
        "id": user["user_id"],
        "name": user["name"],
        "email": user["email"]
    }


@router.post("/login", response_model=TokenResponse)
async def login(credentials: LoginRequest):
    user = await authenticate_user(
        credentials.email,
        credentials.password
    )

    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    access_token = create_access_token(user["user_id"])

    refresh_token, token_id = create_refresh_token(
        user["user_id"]
    )

    now = datetime.now(timezone.utc)

    await save_refresh_token({
        "token_id": token_id,
        "user_id": user["user_id"],
        "revoked": False,
        "created_at": now,
        "expires_at": now + timedelta(
            days=REFRESH_TOKEN_EXPIRE_DAYS
        ),
    })

    return TokenResponse(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="bearer"
    )

@router.post("/refresh")
async def refresh_access_token(data: RefreshTokenRequest):
    try:
        payload = decode_refresh_token(data.refresh_token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    token_id = payload.get("jti")
    user_id = payload.get("sub")

    stored_token = await get_refresh_token(token_id)

    if not stored_token or stored_token["user_id"] != user_id:
        raise HTTPException(
            status_code=401,
            detail="Refresh token revoked or not found"
        )

    await revoke_refresh_token(token_id)

    new_access_token = create_access_token(user_id)
    new_refresh_token, new_token_id = create_refresh_token(user_id)

    now = datetime.now(timezone.utc)

    await save_refresh_token({
        "token_id": new_token_id,
        "user_id": user_id,
        "revoked": False,
        "created_at": now,
        "expires_at": now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
    })

    return {
        "access_token": new_access_token,
        "refresh_token": new_refresh_token,
        "token_type": "bearer"
    }

@router.post("/logout")
async def logout(data: RefreshTokenRequest):
    try:
        payload = decode_refresh_token(data.refresh_token)
    except jwt.InvalidTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired refresh token"
        )

    token_id = payload.get("jti")

    stored_token = await get_refresh_token(token_id)

    if not stored_token:
        raise HTTPException(
            status_code=401,
            detail="Refresh token already revoked or not found"
        )

    await revoke_refresh_token(token_id)

    return {"message": "Successfully logged out"}