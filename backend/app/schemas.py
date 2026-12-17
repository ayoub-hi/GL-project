import datetime as dt

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

from app.models import Role, TicketStatus
from app.types import DbId


class RegisterIn(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)

    @field_validator("name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        value = value.strip()
        if len(value) < 2:
            raise ValueError("Name is too short")
        return value

    @field_validator("password")
    @classmethod
    def check_bytes(cls, value: str) -> str:
        if len(value.encode()) > 72:
            raise ValueError("Password is too long")
        return value


class LoginIn(BaseModel):
    email: EmailStr
    password: str = Field(max_length=200)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    role: Role


class TokenOut(BaseModel):
    access_token: str
    user: UserOut


class ReasonOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    label: str
    duration_minutes: int
    is_priority: bool
    specialty: str

    @field_validator("specialty", mode="before")
    @classmethod
    def specialty_name(cls, value):
        return getattr(value, "name", value)


class DayIn(BaseModel):
    doctor_id: DbId
    date: dt.date
    start_time: dt.time


class DayPatch(BaseModel):
    is_open: bool


class DayOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    doctor: UserOut
    date: dt.date
    start_time: dt.time
    is_open: bool


class TicketIn(BaseModel):
    reason_id: DbId
    patient_name: str | None = Field(default=None, max_length=100)


class StatusIn(BaseModel):
    status: TicketStatus


class TicketOut(BaseModel):
    id: int
    day_id: int
    number: int
    patient_name: str
    reason: str
    is_priority: bool
    status: TicketStatus
    estimated_time: dt.datetime | None
    position: int | None
    date: dt.date | None = None
