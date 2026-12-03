
"""
Conversation memory service using Upstash Redis.

This module stores and retrieves chat messages for each conversation.

Each conversation has its own Redis key, allowing multiple users
to maintain separate conversation histories.
"""

import json

from upstash_redis.asyncio import Redis

from app.core.config import settings


# Create one reusable asynchronous Upstash Redis client.
redis_client = Redis(
    url=settings.upstash_redis_rest_url,
    token=settings.upstash_redis_rest_token
)


# Keep conversation history for up to 24 hours.
CONVERSATION_TTL = 60 * 60 * 24

# Limit stored history to the latest 20 messages per conversation.
MAX_HISTORY_MESSAGES = 20


def get_conversation_key(conversation_id: str) -> str:
    """
    Generate a unique Redis key for a conversation.

    Example:
        conversation:abc123
    """

    return f"conversation:{conversation_id}"


async def save_message(
    conversation_id: str,
    role: str,
    content: str
) -> None:
    """
    Save one message to a conversation's Redis history.

    Args:
        conversation_id: Unique ID identifying the conversation.
        role: Message sender, such as 'user' or 'assistant'.
        content: Actual message text.
    """

    # Convert the message into JSON so Redis can store it as a string.
    message = json.dumps({
        "role": role,
        "content": content
    })

    key = get_conversation_key(conversation_id)

    # Append the new message to the end of the conversation.
    await redis_client.rpush(key, message)

    # Keep only the latest 20 messages.
    await redis_client.ltrim(
        key,
        -MAX_HISTORY_MESSAGES,
        -1
    )

    # Refresh the expiration time whenever a message is saved.
    await redis_client.expire(key, CONVERSATION_TTL)


async def get_conversation_history(
    conversation_id: str
) -> list[dict[str, str]]:
    """
    Retrieve conversation history in chronological order.

    Returns:
        A list of dictionaries containing role and content.
    """

    key = get_conversation_key(conversation_id)

    # LRANGE retrieves all stored messages from oldest to newest.
    stored_messages = await redis_client.lrange(key, 0, -1)

    history = []

    for message in stored_messages:
        # Convert each stored JSON string back into a dictionary.
        history.append(json.loads(message))

    return history


async def clear_conversation(conversation_id: str) -> None:
    """
    Delete the complete history of one conversation.
    """

    key = get_conversation_key(conversation_id)

    await redis_client.delete(key)


# Keep unfinished booking details for up to one hour.
BOOKING_DRAFT_TTL = 60 * 60


def get_booking_draft_key(conversation_id: str) -> str:
    """
    Generate a separate Redis key for a conversation's
    temporary interview booking details.
    """

    return f"booking_draft:{conversation_id}"


async def get_booking_draft(
    conversation_id: str
) -> dict | None:
    """
    Retrieve an unfinished booking from Redis.

    Returns None when the conversation has no active booking.
    """

    key = get_booking_draft_key(conversation_id)

    stored_draft = await redis_client.get(key)

    if stored_draft is None:
        return None

    # Redis normally returns a string, but handle bytes too.
    if isinstance(stored_draft, bytes):
        stored_draft = stored_draft.decode("utf-8")

    return json.loads(stored_draft)


async def save_booking_draft(
    conversation_id: str,
    draft: dict
) -> None:
    """
    Save or update temporary booking details.

    The draft automatically expires after one hour.
    """

    key = get_booking_draft_key(conversation_id)

    await redis_client.set(
        key,
        json.dumps(draft),
        ex=BOOKING_DRAFT_TTL
    )


async def clear_booking_draft(
    conversation_id: str
) -> None:
    """
    Delete temporary booking details after confirmation
    or when the user cancels the booking.
    """

    key = get_booking_draft_key(conversation_id)

    await redis_client.delete(key)
