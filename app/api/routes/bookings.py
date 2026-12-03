
"""
Interview booking API.

This module handles the final booking confirmation
and saves confirmed interview details in SQLite.

The frontend should call this endpoint only after
the candidate has reviewed and confirmed their details.
"""
# Import necessary libraries for API routing, database interaction, and logging.
import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import InterviewBooking

from app.schemas.booking import (
    BookingCreate,
    BookingResponse
)


# Logger for recording database and application errors.
logger = logging.getLogger(__name__)

# Router for interview booking endpoints.
router = APIRouter(
    prefix="/bookings",
    tags=["Interview Bookings"]
)


@router.post(
    "/confirm",
    response_model=BookingResponse,
    status_code=status.HTTP_201_CREATED
)
def confirm_booking(
    request: BookingCreate,
    db: Session = Depends(get_db)
):
    """
    Saves an interview booking after the candidate confirms it.

    The frontend should display the collected details
    and call this endpoint only after explicit confirmation.
    """

    # STEP 1: Check whether this conversation already has a booking.
    existing_booking = db.query(InterviewBooking).filter(
        InterviewBooking.conversation_id == request.conversation_id
    ).first()

    if existing_booking:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="A booking already exists for this conversation."
        )

    # STEP 2: Check whether the requested time slot is already booked.
    existing_slot = db.query(InterviewBooking).filter(
        InterviewBooking.interview_date == request.interview_date,
        InterviewBooking.interview_time == request.interview_time,
        InterviewBooking.status == "confirmed"
    ).first()

    if existing_slot:

        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="This interview time slot is already booked. Please choose another time."
        )

    # STEP 3: Create a new booking record.
    booking = InterviewBooking(
        conversation_id=request.conversation_id,
        name=request.name.strip(),
        email=str(request.email).strip().lower(),
        interview_date=request.interview_date,
        interview_time=request.interview_time,
        status="confirmed"
    )

    try:

        # STEP 4: Save the booking in SQLite.
        db.add(booking)
        db.commit()

        # Retrieve database-generated values.
        db.refresh(booking)

    except Exception as exc:

        # Undo any incomplete database transaction.
        db.rollback()

        logger.exception(
            "Failed to save interview booking."
        )

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save the interview booking."
        ) from exc

    # STEP 5: Return the saved booking.
    return booking
