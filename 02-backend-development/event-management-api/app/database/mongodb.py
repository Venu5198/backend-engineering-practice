from pymongo import AsyncMongoClient
from app.config import MONGODB_URI, MONGODB_DATABASE, MONGODB_COLLECTION

client = AsyncMongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

database = client[MONGODB_DATABASE]
events_collection = database[MONGODB_COLLECTION]
users_collection = database["users"]
refresh_tokens_collection = database["refresh_tokens"]
registrations_collection = database["registrations"]


async def connect_to_mongodb():
    await users_collection.create_index("email", unique=True)

    await client.admin.command("ping")
    print("MongoDB connection successful")
    
    await refresh_tokens_collection.create_index("expires_at",expireAfterSeconds=0)

    await registrations_collection.create_index(
    [("user_id", 1), ("event_id", 1)],
    unique=True,
)


async def close_mongodb_connection():
    await client.close()
    print("MongoDB connection closed")