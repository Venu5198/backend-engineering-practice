from app.database.mongodb import database

refresh_tokens_collection = database["refresh_tokens"]


async def create_refresh_token_index():
    await refresh_tokens_collection.create_index(
        "token_id",
        unique=True
    )

    await refresh_tokens_collection.create_index(
        "expires_at",
        expireAfterSeconds=0
    )


async def save_refresh_token(token_data: dict):
    await refresh_tokens_collection.insert_one(token_data)


async def get_refresh_token(token_id: str):
    return await refresh_tokens_collection.find_one({
        "token_id": token_id,
        "revoked": False
    })


async def revoke_refresh_token(token_id: str):
    await refresh_tokens_collection.update_one(
        {"token_id": token_id},
        {"$set": {"revoked": True}}
    )