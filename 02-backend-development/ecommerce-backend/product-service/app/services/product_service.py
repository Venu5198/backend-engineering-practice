
from datetime import datetime, timezone

from bson import ObjectId
from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError
from fastapi import HTTPException

from app.database import products_collection


def get_object_id(product_id: str):
    if not ObjectId.is_valid(product_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid product ID"
        )

    return ObjectId(product_id)


def serialize_product(product: dict):
    return {
        "id": str(product["_id"]),
        "name": product["name"],
        "description": product["description"],
        "sku": product["sku"],
        "price": product["price"],
        "stock": product["stock"],
        "available": product["stock"] > 0,
        "created_at": product["created_at"],
        "updated_at": product["updated_at"]
    }


async def create_product(product_data: dict):
    now = datetime.now(timezone.utc)

    product = {
        **product_data,
        "created_at": now,
        "updated_at": now
    }

    try:
        result = await products_collection.insert_one(product)
    except DuplicateKeyError:
        raise HTTPException(
            status_code=409,
            detail="Product SKU already exists"
        )

    saved_product = await products_collection.find_one(
        {"_id": result.inserted_id}
    )

    return serialize_product(saved_product)


async def get_all_products():
    products = []

    async for product in products_collection.find():
        products.append(serialize_product(product))

    return products


async def get_product_by_id(product_id: str):
    object_id = get_object_id(product_id)

    product = await products_collection.find_one(
        {"_id": object_id}
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return serialize_product(product)


async def update_product(product_id: str, update_data: dict):
    object_id = get_object_id(product_id)

    update_data = {
        key: value
        for key, value in update_data.items()
        if value is not None
    }

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No valid fields provided for update"
        )

    update_data["updated_at"] = datetime.now(timezone.utc)

    product = await products_collection.find_one_and_update(
        {"_id": object_id},
        {"$set": update_data},
        return_document=ReturnDocument.AFTER
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return serialize_product(product)


async def delete_product(product_id: str):
    object_id = get_object_id(product_id)

    result = await products_collection.delete_one(
        {"_id": object_id}
    )

    if result.deleted_count == 0:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return {"message": "Product deleted successfully"}


async def update_stock(product_id: str, quantity_change: int):
    object_id = get_object_id(product_id)

    if quantity_change == 0:
        raise HTTPException(
            status_code=400,
            detail="Stock change cannot be zero"
        )

    query = {"_id": object_id}

    if quantity_change < 0:
        query["stock"] = {"$gte": -quantity_change}

    product = await products_collection.find_one_and_update(
        query,
        {
            "$inc": {"stock": quantity_change},
            "$set": {"updated_at": datetime.now(timezone.utc)}
        },
        return_document=ReturnDocument.AFTER
    )

    if not product:
        raise HTTPException(
            status_code=409,
            detail="Product not found or insufficient stock"
        )

    return serialize_product(product)


async def check_availability(product_id: str):
    product = await get_product_by_id(product_id)

    return {
        "product_id": product["id"],
        "name": product["name"],
        "available": product["available"],
        "stock": product["stock"]
    }


async def reserve_stock(product_id: str, quantity: int):
    object_id = get_object_id(product_id)

    product = await products_collection.find_one_and_update(
        {
            "_id": object_id,
            "stock": {"$gte": quantity}
        },
        {
            "$inc": {"stock": -quantity},
            "$set": {"updated_at": datetime.now(timezone.utc)}
        },
        return_document=ReturnDocument.AFTER
    )

    if not product:
        raise HTTPException(
            status_code=409,
            detail="Product not found or insufficient stock"
        )

    return serialize_product(product)


async def release_stock(product_id: str, quantity: int):
    object_id = get_object_id(product_id)

    product = await products_collection.find_one_and_update(
        {"_id": object_id},
        {
            "$inc": {"stock": quantity},
            "$set": {"updated_at": datetime.now(timezone.utc)}
        },
        return_document=ReturnDocument.AFTER
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return serialize_product(product)
