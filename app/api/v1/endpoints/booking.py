from typing import List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.booking import BookingResponse
from app.services.rag.booking_service import get_all_bookings, get_booking_by_id

router = APIRouter()


@router.get("/bookings", response_model=List[BookingResponse])
def list_bookings(db: Session = Depends(get_db)) -> List[BookingResponse]:
    return get_all_bookings(db)


@router.get("/bookings/{booking_id}", response_model=BookingResponse)
def get_booking(booking_id: int, db: Session = Depends(get_db)) -> BookingResponse:
    booking = get_booking_by_id(db, booking_id)
    if not booking:
        raise HTTPException(status_code=404, detail="Booking not found")
    return booking