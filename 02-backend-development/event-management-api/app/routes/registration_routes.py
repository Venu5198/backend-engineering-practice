from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import Response

from app.schemas.registration_schema import (
    RegistrationCreate,
    RegistrationResponse,
)

from app.services.auth_dependency import get_current_user

from app.services.registration_service import (
    register_user_for_event,
    list_user_registrations,
    cancel_user_registration,
)


router = APIRouter(
    prefix="/api/v1/registrations",
    tags=["Registrations"],
)


@router.post(
    "",
    response_model=RegistrationResponse,
    status_code=status.HTTP_201_CREATED,
)
async def register_for_event(
    registration_data: RegistrationCreate,
    current_user: dict = Depends(get_current_user),
):
    try:
        return await register_user_for_event(
            current_user["user_id"],
            registration_data.event_id,
        )

    except ValueError as error:
        errors = {
            "event_not_found": (404, "Event not found"),
            "event_full": (409, "Event is full"),
            "already_registered": (409, "Already registered for this event"),
        }

        code, message = errors.get(
            str(error),
            (500, "Registration failed"),
        )

        raise HTTPException(status_code=code, detail=message)


@router.get(
    "/me",
    response_model=list[RegistrationResponse],
)
async def get_my_registrations(
    current_user: dict = Depends(get_current_user),
):
    return await list_user_registrations(
        current_user["user_id"]
    )


@router.delete("/{event_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_my_registration(
    event_id: str,
    current_user: dict = Depends(get_current_user),
):
    cancelled = await cancel_user_registration(
        current_user["user_id"],
        event_id,
    )

    if not cancelled:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Active registration not found",
        )

    return Response(status_code=status.HTTP_204_NO_CONTENT)