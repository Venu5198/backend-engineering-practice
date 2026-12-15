
from app.database.mongodb import users_collection


async def create_user(user_data: dict):
    await users_collection.insert_one(user_data)
    return user_data


async def get_user_by_email(email: str):
    return await users_collection.find_one(
        {"email": email}
    )
