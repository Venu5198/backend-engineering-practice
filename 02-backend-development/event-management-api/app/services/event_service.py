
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
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return await save_event(event)


async def list_events():
    return await get_all_events()


async def retrieve_event(event_id: str):
    return await get_event_by_id(event_id)


async def modify_event(event_id: str, update_data: dict):
    return await update_event(event_id, update_data)


async def remove_event(event_id: str):
    return await delete_event(event_id)
