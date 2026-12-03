
"""
Interview booking API.

This endpoint handles direct booking confirmation
and delegates database operations to booking_service.py.
"""

import logging

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db

from app.schemas.booking import (
    BookingCreate,
    BookingResponse
)

from app.services.booking_service import create_confirmed_booking


logger = logging.getLogger(__name__)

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
    Creates a booking after the candidate confirms their details.
    """

    try:
        # Use the shared service to validate and save the booking.
        booking = create_confirmed_booking(db, request)

        return booking

    except ValueError as exc:

        # Return a conflict response for duplicate bookings
        # or already occupied interview time slots.
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(exc)
        ) from exc

    except Exception as exc:

        logger.exception("Interview booking failed.")

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Unable to save the interview booking."
        ) from exc
