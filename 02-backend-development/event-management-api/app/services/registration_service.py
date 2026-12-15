from app.storage.registration_storage import (
    create_registration,
    get_user_registrations,
    cancel_registration,
)


async def register_user_for_event(user_id: str, event_id: str):
    return await create_registration(user_id, event_id)


async def list_user_registrations(user_id: str):
    return await get_user_registrations(user_id)


async def cancel_user_registration(user_id: str, event_id: str):
    return await cancel_registration(user_id, event_id)