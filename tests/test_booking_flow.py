
"""
Unit tests for the interview booking conversation logic.
"""

from app.services.booking_flow import (
    is_booking_intent,
    is_confirmation,
    is_cancellation,
    start_booking,
    process_booking_message
)


def test_booking_intent_detection():

    assert is_booking_intent(
        "I want to book an interview."
    )

    assert not is_booking_intent(
        "What is this document about?"
    )


def test_confirmation_detection():

    assert is_confirmation("YES")

    assert is_confirmation("confirm booking")

    assert not is_confirmation("maybe later")


def test_cancellation_detection():

    assert is_cancellation("cancel")

    assert is_cancellation("never mind")

    assert not is_cancellation("yes")


def test_complete_booking_conversation():

    # Start a new booking.
    draft = start_booking()

    assert draft["status"] == "collecting"
    assert draft["next_field"] == "name"

    # Collect the candidate's name.
    draft, response = process_booking_message(
        draft,
        "Alex Johnson"
    )

    assert draft["name"] == "Alex Johnson"
    assert draft["next_field"] == "email"

    # Collect the email.
    draft, response = process_booking_message(
        draft,
        "alex@example.com"
    )

    assert draft["email"] == "alex@example.com"
    assert draft["next_field"] == "interview_date"

    # Collect the date.
    draft, response = process_booking_message(
        draft,
        "2027-01-15"
    )

    assert draft["interview_date"] == "2027-01-15"
    assert draft["next_field"] == "interview_time"

    # Collect the time.
    draft, response = process_booking_message(
        draft,
        "10:30"
    )

    assert draft["interview_time"] == "10:30:00"

    # Verify that confirmation is now required.
    assert draft["status"] == "awaiting_confirmation"

    assert "YES" in response
    assert "Alex Johnson" in response


def test_invalid_email_does_not_advance():

    draft = start_booking()

    draft, _ = process_booking_message(
        draft,
        "Alex Johnson"
    )

    draft, response = process_booking_message(
        draft,
        "invalid-email"
    )

    assert draft["email"] is None
    assert draft["next_field"] == "email"
    assert "valid email" in response.lower()


def test_invalid_date_does_not_advance():

    draft = start_booking()

    draft, _ = process_booking_message(draft, "Alex Johnson")
    draft, _ = process_booking_message(draft, "alex@example.com")

    draft, response = process_booking_message(
        draft,
        "not-a-date"
    )

    assert draft["interview_date"] is None
    assert draft["next_field"] == "interview_date"
    assert "valid date" in response.lower()
