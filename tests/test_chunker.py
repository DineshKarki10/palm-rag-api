
from app.services.chunker import (
    fixed_size_chunk,
    paragraph_chunk,
    create_chunks
)

from app.services.extractor import ExtractedPage


def test_fixed_size_chunking():

    text = "A" * 1800

    chunks = fixed_size_chunk(
        text,
        chunk_size=1000,
        overlap=200
    )

    assert len(chunks) == 3
    assert len(chunks[0]) == 1000
    assert len(chunks[1]) == 1000

    # Verify that consecutive chunks overlap.
    assert chunks[0][800:] == chunks[1][:200]


def test_paragraph_chunking():

    text = (
        "First paragraph.\n"
        "Second paragraph.\n"
        "Third paragraph."
    )

    chunks = paragraph_chunk(text)

    assert len(chunks) == 1


def test_long_paragraph_splitting():

    text = "A" * 1500

    chunks = paragraph_chunk(
        text,
        chunk_size=1000,
        overlap=200
    )

    assert len(chunks) == 2


def test_create_chunks():

    pages = [
        ExtractedPage(
            text="First page content.",
            page_number=1
        ),
        ExtractedPage(
            text="Second page content.",
            page_number=2
        )
    ]

    chunks = create_chunks(
        pages,
        strategy="fixed"
    )

    assert len(chunks) == 2
    assert chunks[0].page_number == 1
    assert chunks[1].page_number == 2


def test_invalid_chunking_strategy():

    pages = [
        ExtractedPage(
            text="Some document text.",
            page_number=1
        )
    ]

    try:
        create_chunks(pages, "invalid")
        assert False, "Expected ValueError"

    except ValueError:
        assert True
