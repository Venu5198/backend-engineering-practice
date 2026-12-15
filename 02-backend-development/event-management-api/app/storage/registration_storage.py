
from datetime import datetime, timezone
from uuid import uuid4

from pymongo import ReturnDocument
from pymongo.errors import DuplicateKeyError

from app.database.mongodb import (
    events_collection,
    registrations_collection,
)


async def create_registration(user_id: str, event_id: str):
    # Atomically reserve one available seat.
    event = await events_collection.find_one_and_update(
        {
            "event_id": event_id,
            "$expr": {
                "$lt": [
                    {"$ifNull": ["$registered_count", 0]},
                    "$total_seats",
                ]
            },
        },
        {"$inc": {"registered_count": 1}},
        return_document=ReturnDocument.AFTER,
    )

    if event is None:
        existing_event = await events_collection.find_one(
            {"event_id": event_id}
        )

        if existing_event is None:
            raise ValueError("event_not_found")

        raise ValueError("event_full")

    registration = {
        "registration_id": str(uuid4()),
        "user_id": user_id,
        "event_id": event_id,
        "status": "confirmed",
        "registered_at": datetime.now(timezone.utc),
    }

    try:
        await registrations_collection.insert_one(registration)
        return registration

    except DuplicateKeyError:
        await events_collection.update_one(
            {"event_id": event_id, "registered_count": {"$gt": 0}},
            {"$inc": {"registered_count": -1}},
        )
        raise ValueError("already_registered")

    except Exception:
        await events_collection.update_one(
            {"event_id": event_id, "registered_count": {"$gt": 0}},
            {"$inc": {"registered_count": -1}},
        )
        raise


async def get_user_registrations(user_id: str):
    cursor = registrations_collection.find(
        {"user_id": user_id},
        {"_id": 0},
    )

    return [registration async for registration in cursor]


async def cancel_registration(user_id: str, event_id: str):
    result = await registrations_collection.update_one(
        {
            "user_id": user_id,
            "event_id": event_id,
            "status": "confirmed",
        },
        {"$set": {"status": "cancelled"}},
    )

    if result.modified_count != 1:
        return False

    await events_collection.update_one(
        {
            "event_id": event_id,
            "registered_count": {"$gt": 0},
        },
        {"$inc": {"registered_count": -1}},
    )

    return True
