# Import the required libraries
from dataclasses import dataclass

from app.services.extractor import ExtractedPage


@dataclass
class TextChunk:
    """
    Represents a processed text chunk.
    """

    text: str
    chunk_index: int
    page_number: int | None


# Default chunking configuration.
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200


def fixed_size_chunk(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> list[str]:
    """
    Splits text into fixed-size character windows.

    Consecutive chunks overlap to preserve context.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    chunks = []

    start = 0
    text_length = len(text)

    while start < text_length:

        end = start + chunk_size

        chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Move forward while retaining overlapping characters.
        start += chunk_size - overlap

    return chunks


def paragraph_chunk(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    overlap: int = CHUNK_OVERLAP
) -> list[str]:
    """
    Groups paragraphs into chunks.

    Paragraphs are kept together whenever possible.
    Very long paragraphs are split using fixed-size chunking.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be smaller than chunk size.")

    paragraphs = [
        paragraph.strip()
        for paragraph in text.split("\n")
        if paragraph.strip()
    ]

    chunks = []
    current_chunk = ""

    for paragraph in paragraphs:

        # Split paragraphs that exceed the maximum size.
        if len(paragraph) > chunk_size:

            if current_chunk:
                chunks.append(current_chunk)
                current_chunk = ""

            chunks.extend(
                fixed_size_chunk(
                    paragraph,
                    chunk_size,
                    overlap
                )
            )

            continue

        # Calculate the size if we add this paragraph.
        candidate = (
            f"{current_chunk}\n\n{paragraph}"
            if current_chunk
            else paragraph
        )

        if len(candidate) <= chunk_size:
            current_chunk = candidate

        else:
            # Save the existing chunk.
            if current_chunk:
                chunks.append(current_chunk)

            # Start a new chunk with the current paragraph.
            current_chunk = paragraph

    # Save the final remaining chunk.
    if current_chunk:
        chunks.append(current_chunk)

    return chunks


def create_chunks(
    pages: list[ExtractedPage],
    strategy: str
) -> list[TextChunk]:
    """
    Applies the selected chunking strategy
    to all extracted pages.
    """

    chunking_functions = {
        "fixed": fixed_size_chunk,
        "paragraph": paragraph_chunk
    }

    if strategy not in chunking_functions:
        raise ValueError("Invalid chunking strategy.")

    chunking_function = chunking_functions[strategy]

    all_chunks: list[TextChunk] = []

    for page in pages:

        page_chunks = chunking_function(page.text)

        for chunk in page_chunks:

            all_chunks.append(
                TextChunk(
                    text=chunk,
                    chunk_index=len(all_chunks),
                    page_number=page.page_number
                )
            )

    return all_chunks
