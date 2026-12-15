
from uuid import uuid4
from datetime import datetime, timezone

from pwdlib import PasswordHash

from app.storage.user_storage import (
    create_user,
    get_user_by_email
)

password_hash = PasswordHash.recommended()


async def register_user(user_data: dict):
    existing_user = await get_user_by_email(user_data["email"])

    if existing_user:
        return None

    hashed_password = password_hash.hash(user_data["password"])

    user = {
        "user_id": str(uuid4()),
        "name": user_data["name"],
        "email": user_data["email"],
        "password_hash": hashed_password,
        "role": "user",
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    return await create_user(user)

async def authenticate_user(email: str, password: str):
    user = await get_user_by_email(email)

    if user is None:
        return None

    if not password_hash.verify(password, user["password_hash"]):
        return None

    return user