from fastapi import APIRouter, status

from app.schemas.event_schema import EventCreate
from app.services.event_service import create_event, list_events


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"]
)


@router.post(
    "",
    status_code=status.HTTP_201_CREATED
)
def create_new_event(event_data: EventCreate):

    event_dict = event_data.model_dump()

    created_event = create_event(event_dict)

    return {
        "message": "Event created successfully",
        "event": created_event
    }


@router.get("")
def get_events():

    events = list_events()

    return {
        "total_events": len(events),
        "events": events
    }