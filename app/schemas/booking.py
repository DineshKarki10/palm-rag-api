# Import the necessary libraries
from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class BookingCreate(BaseModel):
    """
    Validates incoming interview booking information.
    """

    conversation_id: str = Field(
        min_length=1,
        max_length=100
    )

    name: str = Field(
        min_length=2,
        max_length=150
    )

    email: EmailStr

    interview_date: date

    interview_time: time


class BookingResponse(BaseModel):
    """
    Defines the structure of a booking API response.
    """

    id: str
    conversation_id: str
    name: str
    email: EmailStr
    interview_date: date
    interview_time: time
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
