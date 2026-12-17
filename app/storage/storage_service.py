
from pathlib import Path
import shutil

from fastapi import UploadFile

from app.core.logger import logger

def save_uploaded_file(
    file: UploadFile,
    destination: Path,
) -> Path:
    """
    Save an uploaded file to the specified destination.
    """
    try:
        with destination.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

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