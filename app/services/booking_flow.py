
"""
Interview booking conversation logic.

This module manages the conversational steps required
to collect interview booking information.

It does not create database records.
Database insertion happens only after explicit confirmation.
"""

from datetime import date, time

from pydantic import EmailStr, TypeAdapter, ValidationError


# Used to validate email addresses.
email_adapter = TypeAdapter(EmailStr)


# Booking fields are collected in this order.
BOOKING_FIELDS = [
    "name",
    "email",
    "interview_date",
    "interview_time"
]


# Questions asked for each missing field.
FIELD_QUESTIONS = {
    "name": "Sure! May I have your full name?",
    "email": "Thanks! What is your email address?",
    "interview_date": (
        "What is your preferred interview date? "
        "Please use YYYY-MM-DD format."
    ),
    "interview_time": (
        "What is your preferred interview time? "
        "Please use 24-hour HH:MM format, for example 10:30."
    )
}


def is_booking_intent(message: str) -> bool:
    """
    Detect common phrases indicating interview booking intent.

    This is a lightweight initial intent detector.
    """

    message = message.lower().strip()

    booking_phrases = [
        "book an interview",
        "schedule an interview",
        "schedule interview",
        "book interview",
        "interview booking",
        "want an interview",
        "want to book",
        "want to schedule",
        "schedule a meeting",
        "book a meeting"
    ]

    return any(
        phrase in message
        for phrase in booking_phrases
    )


def is_confirmation(message: str) -> bool:
    """
    Check whether the user explicitly confirms a booking.
    """

    normalized = message.lower().strip().rstrip(".!?")

    confirmation_phrases = {
        "yes",
        "yes confirm",
        "confirm",
        "confirmed",
        "i confirm",
        "confirm booking",
        "book it",
        "proceed",
        "that's correct",
        "that is correct"
    }

    return normalized in confirmation_phrases


def is_cancellation(message: str) -> bool:
    """
    Detect whether the user wants to cancel the pending booking.
    """

    normalized = message.lower().strip().rstrip(".!?")

    cancellation_phrases = {
        "cancel",
        "cancel booking",
        "cancel it",
        "stop",
        "never mind",
        "nevermind",
        "don't book",
        "do not book"
    }

    return normalized in cancellation_phrases


def start_booking() -> dict:
    """
    Create a new temporary booking draft.
    """

    return {
        "status": "collecting",
        "next_field": "name",
        "name": None,
        "email": None,
        "interview_date": None,
        "interview_time": None
    }


def process_booking_message(
    draft: dict,
    message: str
) -> tuple[dict, str]:
    """
    Process the user's answer to the currently requested field.

    Returns:
        Updated booking draft and assistant response.
    """

    next_field = draft.get("next_field")

    if next_field not in BOOKING_FIELDS:
        raise ValueError("Invalid booking conversation state.")

    value = message.strip()

    if not value:
        return draft, FIELD_QUESTIONS[next_field]

    # Validate the candidate's name.
    if next_field == "name":

        if len(value) < 2 or len(value) > 150:
            return draft, (
                "Please provide a name between 2 and 150 characters."
            )

        draft["name"] = value

    # Validate the candidate's email.
    elif next_field == "email":

        try:
            validated_email = email_adapter.validate_python(value)

            draft["email"] = str(validated_email).lower()

        except ValidationError:
            return draft, (
                "That email address doesn't look valid. "
                "Please enter a valid email address."
            )

    # Validate the interview date.
    elif next_field == "interview_date":

        try:
            parsed_date = date.fromisoformat(value)

            draft["interview_date"] = parsed_date.isoformat()

        except ValueError:
            return draft, (
                "Please enter a valid date using YYYY-MM-DD format."
            )

    # Validate the interview time.
    elif next_field == "interview_time":

        try:
            parsed_time = time.fromisoformat(value)

            # Store time consistently as HH:MM:SS.
            draft["interview_time"] = parsed_time.strftime("%H:%M:%S")

        except ValueError:
            return draft, (
                "Please enter a valid time using 24-hour HH:MM format."
            )

    # Find the next field that has not been collected.
    current_index = BOOKING_FIELDS.index(next_field)

    if current_index + 1 < len(BOOKING_FIELDS):

        next_field = BOOKING_FIELDS[current_index + 1]

        draft["next_field"] = next_field

        return draft, FIELD_QUESTIONS[next_field]

    # All booking information has been collected.
    draft["status"] = "awaiting_confirmation"
    draft["next_field"] = None

    summary = (
        "Please review your interview booking details:\n\n"
        f"Name: {draft['name']}\n"
        f"Email: {draft['email']}\n"
        f"Date: {draft['interview_date']}\n"
        f"Time: {draft['interview_time']}\n\n"
        "Would you like me to confirm this booking? "
        "Please reply YES to confirm or NO to cancel."
    )

    return draft, summary

def is_booking_rejection(message: str) -> bool:
    """
    Check whether the user rejects the booking confirmation.

    This is separate from cancellation because users may simply
    reply with 'no' or 'no thanks'.
    """

    normalized = message.strip().lower()

    rejection_phrases = {
        "no",
        "no thanks",
        "no thank you",
        "don't confirm",
        "do not confirm",
        "not now",
    }

    return normalized in rejection_phrases