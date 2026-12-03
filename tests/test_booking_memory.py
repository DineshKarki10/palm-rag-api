
"""
Integration test for temporary booking state in Upstash Redis.
"""

import uuid
import pytest

from app.services.conversation_memory import (
    get_booking_draft,
    save_booking_draft,
    clear_booking_draft
)


@pytest.mark.asyncio
async def test_booking_draft_round_trip():

    # Use a unique conversation ID to avoid affecting real data.
    conversation_id = f"test-{uuid.uuid4()}"

    draft = {
        "status": "collecting",
        "name": "Alex Johnson",
        "email": "alex@example.com",
        "interview_date": None,
        "interview_time": None
    }

    try:
        # Save the temporary booking.
        await save_booking_draft(conversation_id, draft)

        # Retrieve the saved booking.
        retrieved_draft = await get_booking_draft(conversation_id)

        # Verify that Redis returned the same information.
        assert retrieved_draft == draft

    finally:
        # Always clean up the test record.
        await clear_booking_draft(conversation_id)

    # Verify that the record was deleted.
    assert await get_booking_draft(conversation_id) is None
