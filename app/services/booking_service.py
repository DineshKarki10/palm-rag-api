
"""
Interview booking database service.

This module contains the shared logic for creating
confirmed interview bookings.

It can be used by both:
- The standalone booking confirmation endpoint.
- The conversational RAG chat endpoint.
"""

import logging

from sqlalchemy.orm import Session

from app.db.models import InterviewBooking
from app.schemas.booking import BookingCreate


logger = logging.getLogger(__name__)


def create_confirmed_booking(
    db: Session,
    request: BookingCreate
) -> InterviewBooking:
    """
    Validate booking conflicts and save a confirmed booking.

    Raises:
        ValueError: If the conversation already has a booking
                    or the requested time slot is occupied.
        Exception: If the database operation fails.
    """

    # STEP 1: Prevent duplicate bookings from one conversation.
    existing_booking = db.query(InterviewBooking).filter(
        InterviewBooking.conversation_id == request.conversation_id
    ).first()

    if existing_booking:
        raise ValueError(
            "A booking already exists for this conversation."
        )

    # STEP 2: Prevent two confirmed bookings at the same time.
    existing_slot = db.query(InterviewBooking).filter(
        InterviewBooking.interview_date == request.interview_date,
        InterviewBooking.interview_time == request.interview_time,
        InterviewBooking.status == "confirmed"
    ).first()

    if existing_slot:
        raise ValueError(
            "This interview time slot is already booked. "
            "Please choose another time."
        )

    # STEP 3: Create the booking record.
    booking = InterviewBooking(
        conversation_id=request.conversation_id,
        name=request.name.strip(),
        email=str(request.email).strip().lower(),
        interview_date=request.interview_date,
        interview_time=request.interview_time,
        status="confirmed"
    )

    try:
        # Add the booking to the current transaction.
        db.add(booking)

        # Commit the transaction to SQLite.
        db.commit()

        # Load the database-generated values.
        db.refresh(booking)

        return booking

    except Exception:
        # Undo an incomplete transaction.
        db.rollback()

        logger.exception("Failed to create interview booking.")

        raise
