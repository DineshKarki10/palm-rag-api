
"""
Pydantic schemas for the RAG chat API.

These schemas validate incoming chat requests and
define the structure of the API response.
"""

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    """
    Validates a user's chat message.

    conversation_id is optional because a new conversation
    should be created when the user starts chatting.
    """

    conversation_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    message: str = Field(
        min_length=1,
        max_length=4000
    )

    # Optional: restrict retrieval to one uploaded document.
    document_id: str | None = Field(
        default=None,
        min_length=1,
        max_length=100
    )


class ChatSource(BaseModel):
    """
    Represents one document chunk used to generate an answer.
    """

    document_id: str
    filename: str
    page_number: int | None = None
    chunk_index: int
    score: float


class ChatResponse(BaseModel):
    """
    Defines the response returned by the chat endpoint.
    """

    conversation_id: str
    answer: str
    sources: list[ChatSource]
