
from uuid import uuid4
from datetime import datetime, timezone

from app.storage.event_storage import (
    save_event,
    get_all_events,
    get_event_by_id,
    update_event,
    delete_event,
)


async def create_event(event_data: dict):
    event = {
        "event_id": str(uuid4()),
        **event_data,
        "registered_count": 0,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return await save_event(event)


async def list_events():
    return await get_all_events()


async def retrieve_event(event_id: str):
    return await get_event_by_id(event_id)


async def modify_event(event_id: str, update_data: dict):
    event = await update_event(event_id, update_data)

    if event is not None:
        return event

    existing_event = await get_event_by_id(event_id)

    if existing_event is None:
        return None

    if (
        "total_seats" in update_data
        and update_data["total_seats"] < existing_event.get("registered_count", 0)
    ):
        raise ValueError("capacity_below_registered_count")

    return None


async def remove_event(event_id: str):
    return await delete_event(event_id)
