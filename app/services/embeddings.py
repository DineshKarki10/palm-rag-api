# Import the necessary libraries
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from app.core.config import settings


@lru_cache(maxsize=1)
def get_embedding_model() -> SentenceTransformer:
    """
    Loads the embedding model once.

    Caching prevents repeated model loading
    for every API request.
    """

    model = SentenceTransformer(
        settings.embedding_model,
        device="cpu"
    )

    return model


def generate_embeddings(
    texts: list[str]
) -> list[list[float]]:
    """
    Generates normalized embeddings for text chunks.

    Returns a list of vectors.
    """

    if not texts:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=False,
        normalize_embeddings=True
    )

    return embeddings.tolist()


def get_embedding_dimension() -> int:
    """
    Returns the output dimension of the embedding model.
    """

    model = get_embedding_model()

    return model.get_sentence_embedding_dimension()
