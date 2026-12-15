
from pydantic import BaseModel, ConfigDict, Field
from pydantic import BaseModel, EmailStr, Field, ConfigDict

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
    registered_count: int = 0
    created_at: str

class UserRegister(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserResponse(BaseModel):
    id: str
    name: str
    email: EmailStr
