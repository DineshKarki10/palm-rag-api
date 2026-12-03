
"""
Test connections to Groq and Upstash Redis.

Run from the project root:
    python -m scripts.test_external_services
"""

import asyncio

from app.core.config import settings
from app.services.llm import generate_response
from app.services.conversation_memory import (
    redis_client,
    save_message,
    get_conversation_history,
    clear_conversation,
)


async def test_groq():
    """Send a small test prompt to Groq."""

    print("\nTesting Groq connection...")

    response = await generate_response(
        messages=[
            {
                "role": "user",
                "content": "Reply with exactly: Groq connection successful."
            }
        ]
    )

    print("Groq response:", response)
    print("Groq connection successful!")


async def test_upstash():
    """Write, retrieve, and delete a temporary Redis conversation."""

    print("\nTesting Upstash Redis connection...")

    # Check whether the Redis server responds.
    ping_result = await redis_client.ping()
    print("Redis ping:", ping_result)

    # Use a temporary conversation ID for this test.
    test_id = "connection-test"

    # Save a sample message.
    await save_message(
        conversation_id=test_id,
        role="user",
        content="Testing Upstash Redis."
    )

    # Retrieve the saved message.
    history = await get_conversation_history(test_id)

    print("Retrieved conversation:", history)

    # Remove the temporary test data.
    await clear_conversation(test_id)

    print("Upstash Redis connection successful!")


async def main():
    """Run both external service tests independently."""

    if not settings.groq_api_key or not settings.groq_model:
        print("Groq test skipped: check GROQ_API_KEY and GROQ_MODEL.")

    else:
        try:
            await test_groq()
        except Exception as error:
            print("Groq test failed:", error)

    if not (
        settings.upstash_redis_rest_url
        and settings.upstash_redis_rest_token
    ):
        print("Upstash test skipped: check your REST credentials.")

    else:
        try:
            await test_upstash()
        except Exception as error:
            print("Upstash test failed:", error)


if __name__ == "__main__":
    asyncio.run(main())
