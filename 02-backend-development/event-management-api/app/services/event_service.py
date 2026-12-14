
from uuid import uuid4
from datetime import datetime, timezone

from app.storage.event_storage import (
    save_event,
    get_all_events,
    get_event_by_id,
    update_event,
    delete_event,
)


def create_event(event_data: dict):
    event = {
        "event_id": str(uuid4()),
        **event_data,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }

    return save_event(event)


def list_events():
    return get_all_events()


def retrieve_event(event_id: str):
    return get_event_by_id(event_id)


def modify_event(event_id: str, update_data: dict):
    return update_event(event_id, update_data)


def remove_event(event_id: str):
    return delete_event(event_id)
