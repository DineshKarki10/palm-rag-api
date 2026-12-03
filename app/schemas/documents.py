# Import the necessary libraries
from datetime import datetime

from pydantic import BaseModel, ConfigDict

from typing import Literal


class DocumentResponse(BaseModel):
    """
    Defines the structure of a document API response.
    """

    id: str
    filename: str
    content_type: str
    file_size: int
    chunking_strategy: str
    total_chunks: int
    status: str
    created_at: datetime

    # Allows Pydantic to read data from SQLAlchemy objects.
    model_config = ConfigDict(from_attributes=True)


class DocumentUploadResponse(BaseModel):
    """
    Response returned after successful document ingestion.
    """

    success: bool

    document_id: str

    filename: str

    chunking_strategy: Literal[
        "fixed",
        "paragraph"
    ]

    total_chunks: int

    message: str
