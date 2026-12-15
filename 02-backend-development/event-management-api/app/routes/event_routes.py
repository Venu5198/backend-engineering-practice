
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
async def create_new_event(event_data: EventCreate):
    return await create_event(event_data.model_dump())


@router.get("")
async def get_events():
    events = await list_events()

    return {
        "total_events": len(events),
        "events": events,
    }


@router.get("/{event_id}", response_model=EventResponse)
async def get_event(event_id: str):
    event = await retrieve_event(event_id)

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event


@router.put("/{event_id}", response_model=EventResponse)
async def replace_event(event_id: str, event_data: EventCreate):
    existing_event = await retrieve_event(event_id)

    if existing_event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return await modify_event(
        event_id,
        event_data.model_dump(),
    )

    try:
        return await modify_event(
            event_id,
            event_data.model_dump(),
        )
    except ValueError as error:
        handle_event_update_error(error)


@router.patch("/{event_id}", response_model=EventResponse)
async def partially_update_event(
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

    try:
        event = await modify_event(event_id, update_data)
    except ValueError as error:
        if str(error) == "capacity_below_registered_count":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Total seats cannot be lower than confirmed registrations",
            )
        raise

    if event is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return event
    try:
        event = await modify_event(event_id, update_data)
    except ValueError as error:
        handle_event_update_error(error)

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
async def delete_existing_event(event_id: str):
    deleted = await remove_event(event_id)

    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Event not found",
        )

    return None

def handle_event_update_error(error: ValueError):
    if str(error) == "capacity_below_registered_count":
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Total seats cannot be lower than confirmed registrations",
        )
    raise error
    
