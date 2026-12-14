from pydantic import BaseModel, Field, ConfigDict


class EventCreate(BaseModel):

    model_config = ConfigDict(str_strip_whitespace=True)

    event_name: str = Field( min_length=3, max_length=100)

    location: str = Field( min_length=2, max_length=100)

    organizer: str = Field( min_length=2, max_length=100)

    total_seats: int = Field( gt=0 )