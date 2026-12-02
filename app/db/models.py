# Import the necessary libraries

import uuid

from datetime import date, datetime, time, timezone

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    Integer,
    String,
    Time
)

from sqlalchemy.orm import Mapped, mapped_column

from app.db.session import Base


def utc_now():
    """
    Returns the current UTC time.

    SQLite does not consistently preserve timezone
    information, so we store UTC as a naive datetime.
    """
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Document(Base):
    """
    Stores metadata about uploaded documents.

    The actual document chunks and embeddings
    will be stored separately in Qdrant.
    """

    __tablename__ = "documents"

    __table_args__ = (
        CheckConstraint(
            "file_size >= 0",
            name="check_document_file_size"
        ),
        CheckConstraint(
            "total_chunks >= 0",
            name="check_document_total_chunks"
        ),
    )

    # Unique document identifier
    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # Original document filename
    filename: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        index=True
    )

    # MIME type, such as application/pdf
    content_type: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    # Original file size in bytes
    file_size: Mapped[int] = mapped_column(
        Integer,
        nullable=False
    )

    # Where the uploaded file is stored locally
    storage_path: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True
    )

    # Selected chunking strategy
    chunking_strategy: Mapped[str] = mapped_column(
        String(30),
        nullable=False
    )

    # Number of generated text chunks
    total_chunks: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0
    )

    # Document processing status
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="pending"
    )

    # Document creation timestamp
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=utc_now
    )


class InterviewBooking(Base):
    """
    Stores completed interview bookings.
    """

    __tablename__ = "interview_bookings"

    id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid.uuid4())
    )

    # Identifies the conversation that created the booking
    conversation_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        index=True
    )

    # Candidate information
    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False
    )

    email: Mapped[str] = mapped_column(
        String(320),
        nullable=False
    )

    # Interview schedule
    interview_date: Mapped[date] = mapped_column(
        Date,
        nullable=False
    )

    interview_time: Mapped[time] = mapped_column(
        Time,
        nullable=False
    )

    # A record is created only after confirmation
    status: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default="confirmed"
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        default=utc_now
    )
