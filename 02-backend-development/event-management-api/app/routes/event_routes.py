
from fastapi import APIRouter, HTTPException, status

from app.schemas.event_schema import (
    EventCreate,
    EventUpdate,
    EventResponse,
)

from app.services.event_service import (
    create_event,
    list_events,
    retrieve_event,
    modify_event,
    remove_event,
)


router = APIRouter(
    prefix="/api/v1/events",
    tags=["Events"],
)


@router.post(
    "",
    response_model=EventResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_new_event(event_data: EventCreate):
    return create_event(event_data.model_dump())


@router.get("")
def get_events():
    events = list_events()

    return {
        "total_events": len(events),
        "events": events,
    }


@router.get("/{event_id}", response_model=EventResponse)
def get_event(event_id: str):
    event = retrieve_event(event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


@router.put("/{event_id}", response_model=EventResponse)
def replace_event(event_id: str, event_data: EventCreate):
    existing_event = retrieve_event(event_id)

    if existing_event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return modify_event(event_id, event_data.model_dump())


@router.patch("/{event_id}", response_model=EventResponse)
def partially_update_event(
    event_id: str,
    event_data: EventUpdate,
):
    update_data = event_data.model_dump(exclude_unset=True)

    if not update_data or any(
    value is None for value in update_data.values()
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="At least one field must be provided",
        )

    event = modify_event(event_id, update_data)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


@router.delete(
    "/{event_id}",
    status_code=status.HTTP_204_NO_CONTENT,
)
def delete_existing_event(event_id: str):
    deleted = remove_event(event_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return None
