# Importing the required libraries 
import logging
import uuid

from pathlib import Path
from typing import Literal

from fastapi import (
    APIRouter,
    Depends,
    File,
    Form,
    HTTPException,
    UploadFile,
    status
)

from sqlalchemy.orm import Session

from app.db.session import get_db
from app.db.models import Document

from app.schemas.documents import DocumentUploadResponse

from app.services.extractor import extract_text
from app.services.chunker import create_chunks
from app.services.embeddings import (
    generate_embeddings,
    get_embedding_dimension
)

from app.services.file_storage import save_uploaded_file

from app.services.vector_store import (
    ensure_collection,
    store_chunks,
    delete_document_chunks
)


# Initialize logger for tracking errors and application events.
logger = logging.getLogger(__name__)

# Create the API router for document-related endpoints.
router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_201_CREATED
)
def upload_document(
    file: UploadFile = File(...),

    # Allow users to select one of our two chunking strategies.
    chunking_strategy: Literal[
        "fixed",
        "paragraph"
    ] = Form("fixed"),

    # FastAPI automatically provides a database session.
    db: Session = Depends(get_db)
):
    """
    Uploads a document, extracts its text,
    creates chunks, generates embeddings
    and stores them in Qdrant.
    """

    # Initialize tracking variables for error handling.
    file_path = None
    document = None
    vectors_stored = False

    try:

        # STEP 1: Save and validate the uploaded file.
        # Only PDF and TXT files are accepted.
        try:
            file_path, file_size, filename = (
                save_uploaded_file(file)
            )

        except ValueError as exc:

            # Convert file validation errors into HTTP responses.
            message = str(exc)

            error_status = (
                status.HTTP_413_REQUEST_ENTITY_TOO_LARGE
                if "10 MB limit" in message
                else status.HTTP_400_BAD_REQUEST
            )

            raise HTTPException(
                status_code=error_status,
                detail=message
            )

        # Determine content type from the validated file extension.
        extension = Path(filename).suffix.lower()

        content_type = (
            "application/pdf"
            if extension == ".pdf"
            else "text/plain"
        )

        # STEP 2: Extract text from the uploaded document.
        # PDF files are extracted page by page.
        # TXT files are extracted as plain text.
        try:
            pages = extract_text(str(file_path))

        except Exception as exc:
            logger.warning(
                "Document extraction failed: %s",
                exc
            )

            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Unable to extract readable text from the document."
            )

        # STEP 3: Apply the selected chunking strategy.
        # The user can choose either fixed-size or paragraph-based chunking.
        chunks = create_chunks(
            pages=pages,
            strategy=chunking_strategy
        )

        # Ensure that the document generated at least one chunk.
        if not chunks:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="No text chunks were generated."
            )

        # STEP 4: Create a pending database record.
        # We initially mark the document as processing.
        document = Document(
            id=str(uuid.uuid4()),
            filename=filename,
            content_type=content_type,
            file_size=file_size,
            storage_path=str(file_path),
            chunking_strategy=chunking_strategy,
            total_chunks=0,
            status="processing"
        )

        # Save the document metadata in SQLite.
        db.add(document)
        db.commit()
        db.refresh(document)

        # STEP 5: Generate embeddings locally.
        # Each text chunk is converted into a 384-dimensional vector.
        embeddings = generate_embeddings(
            [chunk.text for chunk in chunks]
        )

        # STEP 6: Ensure the Qdrant collection exists.
        # The collection must use the same dimension as our embedding model.
        vector_dimension = get_embedding_dimension()

        ensure_collection(vector_dimension)

        # STEP 7: Store vectors and payloads in Qdrant.
        # Each vector is associated with its original text and metadata.
        store_chunks(
            document_id=document.id,
            filename=filename,
            strategy=chunking_strategy,
            chunks=chunks,
            embeddings=embeddings
        )

        # Track successful vector storage for possible cleanup.
        vectors_stored = True

        # STEP 8: Mark the document as completed.
        # At this point, its vectors have been successfully stored.
        document.total_chunks = len(chunks)
        document.status = "completed"

        # Save the final processing status in SQLite.
        db.commit()
        db.refresh(document)

        # STEP 9: Return the API response.
        # Pydantic validates the response against our response schema.
        return DocumentUploadResponse(
            success=True,
            document_id=document.id,
            filename=document.filename,
            chunking_strategy=document.chunking_strategy,
            total_chunks=document.total_chunks,
            message="Document processed successfully."
        )

    # HANDLE EXPECTED HTTP ERRORS.
    except HTTPException:

        # If the document hasn't been registered in SQLite,
        # remove the uploaded file to avoid unnecessary storage.
        if document is None and file_path is not None:
            file_path.unlink(missing_ok=True)

        # Re-raise the original HTTP exception.
        raise

    # HANDLE UNEXPECTED ERRORS.
    except Exception as exc:

        # Log the complete error for debugging.
        logger.exception(
            "Unexpected document ingestion failure."
        )

        # Remove vectors if storage succeeded
        # but a later operation failed.
        if vectors_stored and document is not None:

            try:
                delete_document_chunks(document.id)

            except Exception:
                logger.exception(
                    "Failed to clean up document vectors."
                )

        # Mark the database record as failed.
        if document is not None:

            try:
                # Roll back any pending database transaction.
                db.rollback()

                # Update the document processing status.
                document.status = "failed"

                # Save the failure status.
                db.commit()

            except Exception:
                db.rollback()

                logger.exception(
                    "Failed to update document status."
                )

        # If the document was never registered in SQLite,
        # remove its uploaded file.
        if document is None and file_path is not None:
            file_path.unlink(missing_ok=True)

        # Return a generic error instead of exposing internal details.
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Document processing failed. Please try again."
        ) from exc

    finally:

        # Always close the uploaded file,
        # regardless of whether processing succeeds or fails.
        file.file.close()
