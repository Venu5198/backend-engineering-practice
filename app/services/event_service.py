from uuid import uuid4
from datetime import datetime, timezone

from app.storage.event_storage import save_event, get_all_events


def create_event(event_data: dict):

    event = {
        "event_id": str(uuid4()),
        "event_name": event_data["event_name"],
        "location": event_data["location"],
        "organizer": event_data["organizer"],
        "total_seats": event_data["total_seats"],
        "created_at": datetime.now(timezone.utc).isoformat()
    }

    saved_event = save_event(event)

    return saved_event


def list_events():

    return get_all_events()