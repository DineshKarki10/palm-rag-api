# Import the necessary libraries
from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class ExtractedPage:
    """
    Represents extracted text from a document page.

    TXT files will use page_number=None.
    """

    text: str
    page_number: int | None


def extract_text(file_path: str) -> list[ExtractedPage]:
    """
    Extract text from PDF or TXT files.

    Returns a list of ExtractedPage objects.
    """

    path = Path(file_path)
    extension = path.suffix.lower()

    extracted_pages: list[ExtractedPage] = []

    if extension == ".pdf":

        # Open the PDF document.
        reader = PdfReader(str(path))

        # Extract text from each page.
        for page_number, page in enumerate(reader.pages, start=1):

            page_text = page.extract_text() or ""

            page_text = page_text.strip()

            if page_text:
                extracted_pages.append(
                    ExtractedPage(
                        text=page_text,
                        page_number=page_number
                    )
                )

    elif extension == ".txt":

        # utf-8-sig also handles UTF-8 files with a BOM.
        text = path.read_text(encoding="utf-8-sig")

        text = text.strip()

        if text:
            extracted_pages.append(
                ExtractedPage(
                    text=text,
                    page_number=None
                )
            )

    else:
        raise ValueError("Unsupported file format.")

    if not extracted_pages:
        raise ValueError("No readable text found in the document.")

    return extracted_pages
