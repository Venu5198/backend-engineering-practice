
from datetime import datetime, timezone

from bson import ObjectId
from fastapi import HTTPException
from pymongo import ReturnDocument
import httpx

from app.database import orders_collection


PRODUCT_SERVICE_URL = "http://127.0.0.1:8001"


def serialize_order(order: dict):
    return {
        "id": str(order["_id"]),
        "customer_name": order["customer_name"],
        "customer_email": order["customer_email"],
        "items": order["items"],
        "total_amount": order["total_amount"],
        "status": order["status"],
        "created_at": order["created_at"],
        "updated_at": order["updated_at"]
    }


def get_order_object_id(order_id: str):
    if not ObjectId.is_valid(order_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid order ID"
        )

    return ObjectId(order_id)


async def create_order(order_data: dict):
    reserved_items = []
    order_items = []
    total_amount = 0

    async with httpx.AsyncClient(timeout=10.0) as client:

        try:
            for item in order_data["items"]:

                response = await client.post(
                    f"{PRODUCT_SERVICE_URL}/products/"
                    f"{item['product_id']}/stock/reserve",
                    json={"quantity": item["quantity"]}
                )

                if response.status_code >= 400:
                    raise HTTPException(
                        status_code=409,
                        detail=f"Unable to reserve product stock: "
                               f"{response.text}"
                    )

                product = response.json()

                reserved_items.append(item)

                item_total = product["price"] * item["quantity"]
                total_amount += item_total

                order_items.append({
                    "product_id": product["id"],
                    "product_name": product["name"],
                    "sku": product["sku"],
                    "price": product["price"],
                    "quantity": item["quantity"],
                    "subtotal": item_total
                })

            now = datetime.now(timezone.utc)

            order = {
                "customer_name": order_data["customer_name"],
                "customer_email": order_data["customer_email"],
                "items": order_items,
                "total_amount": total_amount,
                "status": "placed",
                "created_at": now,
                "updated_at": now
            }

            result = await orders_collection.insert_one(order)

            saved_order = await orders_collection.find_one(
                {"_id": result.inserted_id}
            )

            return serialize_order(saved_order)

        except Exception as error:

            # Restore stock if order creation fails.
            for item in reversed(reserved_items):
                try:
                    await client.post(
                        f"{PRODUCT_SERVICE_URL}/products/"
                        f"{item['product_id']}/stock/release",
                        json={"quantity": item["quantity"]}
                    )
                except httpx.HTTPError:
                    pass

            if isinstance(error, HTTPException):
                raise error

            raise HTTPException(
                status_code=500,
                detail="Failed to create order"
            )


async def get_all_orders():
    orders = []

    async for order in orders_collection.find():
        orders.append(serialize_order(order))

    return orders


async def get_order_by_id(order_id: str):
    object_id = get_order_object_id(order_id)

    order = await orders_collection.find_one(
        {"_id": object_id}
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return serialize_order(order)


async def cancel_order(order_id: str):
    object_id = get_order_object_id(order_id)

    order = await orders_collection.find_one(
        {"_id": object_id}
    )

    if not order:
        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    if order["status"] == "cancelled":
        raise HTTPException(
            status_code=409,
            detail="Order is already cancelled"
        )

    if order["status"] != "placed":
        raise HTTPException(
            status_code=409,
            detail="Order cannot be cancelled"
        )

    async with httpx.AsyncClient(timeout=10.0) as client:

        for item in order["items"]:
            response = await client.post(
                f"{PRODUCT_SERVICE_URL}/products/"
                f"{item['product_id']}/stock/release",
                json={"quantity": item["quantity"]}
            )

            if response.status_code >= 400:
                raise HTTPException(
                    status_code=502,
                    detail="Unable to release product stock"
                )

    updated_order = await orders_collection.find_one_and_update(
        {
            "_id": object_id,
            "status": "placed"
        },
        {
            "$set": {
                "status": "cancelled",
                "updated_at": datetime.now(timezone.utc)
            }
        },
        return_document=ReturnDocument.AFTER
    )

    if not updated_order:
        raise HTTPException(
            status_code=409,
            detail="Order status changed during cancellation"
        )

    return serialize_order(updated_order)
