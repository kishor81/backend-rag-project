from typing import Dict, Any, List
from sqlalchemy.orm import Session
from app.db.models import Booking


def save_booking(db: Session, booking_data: Dict[str, Any]) -> Booking:
    booking: Booking = Booking(
        name=booking_data.get("name"),
        email=booking_data.get("email"),
        interview_date=booking_data.get("interview_date"),
        interview_time=booking_data.get("interview_time"),
    )
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking


def get_all_bookings(db: Session) -> List[Booking]:
    return db.query(Booking).order_by(Booking.id.desc()).all()


def get_booking_by_id(db: Session, booking_id: int) -> Booking | None:
    return db.query(Booking).filter(Booking.id == booking_id).first()