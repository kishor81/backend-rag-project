from pydantic import BaseModel
from datetime import datetime


class IngestionResponse(BaseModel):
    filename: str
    chunk_strategy: str
    total_chunks: int
    created_at: datetime

    class Config:
        from_attributes = True