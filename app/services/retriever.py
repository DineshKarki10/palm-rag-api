# importing necessary modules and functions
from app.core.config import settings

from app.services.embeddings import generate_embeddings
from app.services.vector_store import get_qdrant_client

from qdrant_client.models import (
    FieldCondition,
    Filter,
    MatchValue
)


def retrieve_relevant_chunks(
    query: str,
    limit: int = 5,
    document_id: str | None = None
) -> list[dict]:
    """
    Retrieve the most relevant document chunks from Qdrant.

    Args:
        query: The user's question.
        limit: Maximum number of chunks to retrieve.
        document_id: Optional document ID to restrict the search.

    Returns:
        A list of dictionaries containing:
        - text
        - filename
        - document_id
        - page_number
        - chunk_index
        - score
    """

    # STEP 1: Validate the user's query.
    if not query or not query.strip():
        raise ValueError("Search query cannot be empty.")

    if limit < 1 or limit > 20:
        raise ValueError("Limit must be between 1 and 20.")

    # STEP 2: Convert the question into an embedding.
    # We use the exact same embedding model as document ingestion.
    query_embedding = generate_embeddings([query.strip()])[0]

    # STEP 3: Get the existing Qdrant client.
    client = get_qdrant_client()

    # STEP 4: Optionally restrict retrieval to one document.
    query_filter = None

    if document_id:
        query_filter = Filter(
            must=[
                FieldCondition(
                    key="document_id",
                    match=MatchValue(value=document_id)
                )
            ]
        )

    # STEP 5: Search for the most similar vectors.
    # Qdrant uses cosine similarity because that is how
    # the collection was configured during ingestion.
    search_results = client.query_points(
        collection_name=settings.qdrant_collection,
        query=query_embedding,
        query_filter=query_filter,
        limit=limit,
        with_payload=True
    )

    # STEP 6: Extract the original text and source metadata.
    retrieved_chunks = []

    for point in search_results.points:

        # Safely retrieve the payload stored during ingestion.
        payload = point.payload or {}

        # Ignore points that do not contain actual text.
        if not payload.get("text"):
            continue

        retrieved_chunks.append({
            "text": payload.get("text"),
            "document_id": payload.get("document_id"),
            "filename": payload.get("filename"),
            "page_number": payload.get("page_number"),
            "chunk_index": payload.get("chunk_index"),
            "score": point.score
        })

    return retrieved_chunks
