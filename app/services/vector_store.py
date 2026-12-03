# Import the necessary libraries 
from functools import lru_cache
from uuid import uuid4

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchValue,
    PointStruct,
    VectorParams
)

from app.core.config import settings
from app.services.chunker import TextChunk


@lru_cache(maxsize=1)
def get_qdrant_client() -> QdrantClient:
    """
    Creates and caches the Qdrant client.
    """

    if not settings.qdrant_url or not settings.qdrant_api_key:
        raise RuntimeError(
            "Qdrant credentials are not configured."
        )

    return QdrantClient(
        url=settings.qdrant_url,
        api_key=settings.qdrant_api_key,
        timeout=30
    )


def ensure_collection(vector_size: int) -> None:
    """
    Creates the Qdrant collection if it doesn't exist.
    """

    client = get_qdrant_client()

    collection_name = settings.qdrant_collection

    if not client.collection_exists(collection_name):

        client.create_collection(
            collection_name=collection_name,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )


def store_chunks(
    document_id: str,
    filename: str,
    strategy: str,
    chunks: list[TextChunk],
    embeddings: list[list[float]]
) -> None:
    """
    Stores document chunks and embeddings in Qdrant.
    """

    if len(chunks) != len(embeddings):
        raise ValueError(
            "Number of chunks and embeddings must match."
        )

    if not chunks:
        raise ValueError("No chunks to store.")

    client = get_qdrant_client()

    points = []

    for chunk, embedding in zip(chunks, embeddings):

        point = PointStruct(
            id=str(uuid4()),

            vector=embedding,

            payload={
                "document_id": document_id,
                "filename": filename,
                "text": chunk.text,
                "chunk_index": chunk.chunk_index,
                "page_number": chunk.page_number,
                "chunking_strategy": strategy
            }
        )

        points.append(point)

    client.upsert(
        collection_name=settings.qdrant_collection,
        points=points,
        wait=True
    )


def delete_document_chunks(document_id: str) -> None:
    """
    Deletes all vector points belonging to a document.

    Useful for cleanup after a failed ingestion.
    """

    client = get_qdrant_client()

    client.delete(
        collection_name=settings.qdrant_collection,
        points_selector=Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        ),
        wait=True
    )
