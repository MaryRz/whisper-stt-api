
from pathlib import Path

from fastapi import UploadFile

from app.core.logger import logger


class UploadTooLargeError(Exception):
    """Raised when an uploaded file exceeds the maximum allowed size."""
    pass


def save_uploaded_file(
    file: UploadFile,
    destination: Path,
    max_size: int,
) -> Path:
    """
    Save an uploaded file in chunks.
    Reject files that exceed the maximum allowed size.
    """
    total_size = 0
    chunk_size = 1024 * 1024  # 1 MB

    try:
        with destination.open("wb") as buffer:
            while True:
                remaining = max_size - total_size

                chunk = file.file.read(
                    min(chunk_size, remaining + 1)
                )

                if not chunk:
                    break

                if len(chunk) > remaining:
                    raise UploadTooLargeError(
                        "Uploaded file exceeds the maximum allowed size."
                    )

                buffer.write(chunk)
                total_size += len(chunk)

    except Exception:
        try:
            if destination.exists():
                destination.unlink()
        except OSError:
            pass

        raise

    return destination


def delete_uploaded_file(file_path: Path) -> None:
    """
    Delete a temporary uploaded file.
    """
    try:
        if file_path.exists():
            file_path.unlink()

    except OSError:
        logger.exception(
            "Failed to delete temporary file: %s",
            file_path,
        )
        raise