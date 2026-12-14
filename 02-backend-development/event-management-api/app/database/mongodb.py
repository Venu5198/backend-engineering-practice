from pymongo import AsyncMongoClient
from app.config import MONGODB_URI, MONGODB_DATABASE, MONGODB_COLLECTION

client = AsyncMongoClient(
    MONGODB_URI,
    serverSelectionTimeoutMS=5000
)

database = client[MONGODB_DATABASE]
events_collection = database[MONGODB_COLLECTION]


async def connect_to_mongodb():
    await client.admin.command("ping")
    print("MongoDB connection successful")


async def close_mongodb_connection():
    await client.close()
    print("MongoDB connection closed")