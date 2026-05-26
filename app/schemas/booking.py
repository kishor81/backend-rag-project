from pydantic import BaseModel
from datetime import datetime


class BookingResponse(BaseModel):
    id: int
    name: str
    email: str
    interview_date: str
    interview_time: str
    created_at: datetime

    class Config:
        from_attributes = True