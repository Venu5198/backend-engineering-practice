from pymongo import AsyncMongoClient

MONGODB_URL = "mongodb://127.0.0.1:27017"

client = AsyncMongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000
)

database = client["ecommerce_orders"]

orders_collection = database["orders"]


async def connect_to_database():
    await client.admin.command("ping")

    await orders_collection.create_index("customer_email")

    print("Order Service connected to MongoDB")


async def close_database_connection():
    await client.close()