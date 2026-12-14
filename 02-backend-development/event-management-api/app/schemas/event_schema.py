
from pydantic import BaseModel, ConfigDict, Field


class EventCreate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    event_name: str = Field(min_length=3, max_length=100)
    location: str = Field(min_length=2, max_length=100)
    organizer: str = Field(min_length=2, max_length=100)
    total_seats: int = Field(gt=0)


class EventUpdate(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    event_name: str | None = Field(default=None, min_length=3, max_length=100)
    location: str | None = Field(default=None, min_length=2, max_length=100)
    organizer: str | None = Field(default=None, min_length=2, max_length=100)
    total_seats: int | None = Field(default=None, gt=0)


class EventResponse(BaseModel):
    event_id: str
    event_name: str
    location: str
    organizer: str
    total_seats: int
    created_at: str
