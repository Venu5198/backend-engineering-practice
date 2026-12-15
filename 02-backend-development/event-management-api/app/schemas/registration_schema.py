from datetime import datetime
from typing import Literal

from pydantic import BaseModel


class RegistrationCreate(BaseModel):
    event_id: str


class RegistrationResponse(BaseModel):
    registration_id: str
    user_id: str
    event_id: str
    status: Literal["confirmed", "cancelled"]
    registered_at: datetime