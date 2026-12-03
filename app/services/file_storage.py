
import re
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


# Maximum file size: 10 MB.
MAX_UPLOAD_SIZE = 10 * 1024 * 1024

UPLOAD_DIRECTORY = Path("data/uploads")

ALLOWED_EXTENSIONS = {".pdf", ".txt"}


def save_uploaded_file(
    file: UploadFile
) -> tuple[Path, int, str]:
    """
    Validates and saves an uploaded document.

    Returns:
        file_path, file_size, safe_filename
    """

    if not file.filename:
        raise ValueError("Filename is required.")

    # Extract and validate the extension.
    extension = Path(file.filename).suffix.lower()

    if extension not in ALLOWED_EXTENSIONS:
        raise ValueError(
            "Only PDF and TXT files are supported."
        )

    # Remove any directory information from the filename.
    original_name = Path(file.filename).name

    # Sanitize the filename.
    safe_filename = re.sub(
        r"[^A-Za-z0-9._-]",
        "_",
        original_name
    )

    safe_filename = safe_filename[:200]

    # Generate a unique filename to prevent collisions.
    document_id = str(uuid4())

    stored_filename = (
        f"{document_id}_{safe_filename}"
    )

    # Create the upload directory if necessary.
    UPLOAD_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = UPLOAD_DIRECTORY / stored_filename

    file_size = 0

    try:

        with file_path.open("wb") as destination:

            while True:

                # Read the file in 1 MB blocks.
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)

                # Prevent oversized uploads.
                if file_size > MAX_UPLOAD_SIZE:
                    raise ValueError(
                        "File exceeds the 10 MB limit."
                    )

                destination.write(chunk)

    except Exception:

        # Remove partially written files.
        file_path.unlink(missing_ok=True)

        raise

    if file_size == 0:
        file_path.unlink(missing_ok=True)

        raise ValueError("Uploaded file is empty.")

    return file_path, file_size, safe_filename
