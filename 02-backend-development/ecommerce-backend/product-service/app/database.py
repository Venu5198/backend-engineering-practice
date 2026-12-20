from pymongo import AsyncMongoClient

MONGODB_URL = "mongodb://127.0.0.1:27017"

client = AsyncMongoClient(
    MONGODB_URL,
    serverSelectionTimeoutMS=5000
)

database = client["ecommerce_products"]

products_collection = database["products"]


async def connect_to_database():
    await client.admin.command("ping")

    await products_collection.create_index(
        "sku",
        unique=True
    )

    print("Product Service connected to MongoDB")


async def close_database_connection():
    await client.close()