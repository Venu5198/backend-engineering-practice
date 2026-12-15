
from app.database.mongodb import events_collection
from pymongo import ReturnDocument


async def save_event(event: dict):
    await events_collection.insert_one(event)
    return event


async def get_all_events():
    cursor = events_collection.find(
        {},
        {"_id": 0},
    )

    return [event async for event in cursor]


async def get_event_by_id(event_id: str):
    return await events_collection.find_one(
        {"event_id": event_id},
        {"_id": 0},
    )


async def update_event(event_id: str, update_data: dict):
    query = {"event_id": event_id}

    # Do not allow capacity below confirmed registrations.
    if "total_seats" in update_data:
        query["$expr"] = {
            "$lte": [
                {"$ifNull": ["$registered_count", 0]},
                update_data["total_seats"],
            ]
        }

    return await events_collection.find_one_and_update(
        query,
        {"$set": update_data},
        projection={"_id": 0},
        return_document=ReturnDocument.AFTER,
    )


async def delete_event(event_id: str):
    result = await events_collection.delete_one(
        {"event_id": event_id}
    )

    return result.deleted_count > 0
