from fastapi import (
    APIRouter,
    UploadFile,
    File,
    HTTPException,
)

from app.core.config import UPLOAD_DIR, MAX_UPLOAD_SIZE
from app.core.logger import logger
from app.storage.storage_service import (
    save_uploaded_file,
    delete_uploaded_file,
    UploadTooLargeError,
)

from app.schemas.transcription import TranscriptionResponse
from app.services.whisper_service import transcribe_audio
from app.services.audio_validator import validate_audio_file
from app.utils.file_manager import (
    generate_safe_filename,
    is_allowed_file,
)

from starlette.concurrency import run_in_threadpool

router = APIRouter(tags=["Speech To Text"])


@router.get("/")
def health():
    return {"status": "running"}


@router.post(
    "/transcribe",
    summary="Transcribe an audio file",
    response_model=TranscriptionResponse,
)
async def transcribe(
    file: UploadFile = File(...)
):
    logger.info(
        "Received transcription request: filename=%s",
        file.filename,
    )

    if not file.filename:
        logger.warning("Request rejected: missing filename.")

        raise HTTPException(
            status_code=400,
            detail="Filename is missing.",
        )

    if not is_allowed_file(file.filename):
        logger.warning(
            "Unsupported file format: %s",
            file.filename,
        )

        raise HTTPException(
            status_code=400,
            detail="Unsupported audio format.",
        )

    safe_filename = generate_safe_filename(file.filename)
    file_path = UPLOAD_DIR / safe_filename

    try:
        save_uploaded_file(
            file=file,
            destination=file_path,
            max_size=MAX_UPLOAD_SIZE,
        )

    except UploadTooLargeError:
        logger.warning(
            "Upload rejected: file exceeds maximum size of %s bytes.",
            MAX_UPLOAD_SIZE,
        )
        raise HTTPException(
            status_code=413,
            detail="Uploaded file exceeds the maximum allowed size (25 MB).",
        )

    logger.info(
        "File uploaded successfully: %s",
        safe_filename,
    )

    try:
        is_valid_audio = await run_in_threadpool(
            validate_audio_file,
            file_path,
        )

        if not is_valid_audio:
            logger.warning(
                "Audio validation rejected: %s",
                safe_filename,
            )

            raise HTTPException(
                status_code=400,
                detail="Invalid or unsupported audio file.",
            )

        logger.info(
            "Starting transcription: %s",
            safe_filename,
        )

        text = await run_in_threadpool(
            transcribe_audio,
            str(file_path),
        )

        logger.info(
            "Transcription completed successfully: %s",
            safe_filename,
        )

    except HTTPException:
        raise

    except Exception:
        logger.exception(
            "Audio processing failed: %s",
            safe_filename,
        )
        raise


    finally:

        try:

            delete_uploaded_file(file_path)


        except OSError:

            pass


        else:

            logger.info(

                "Temporary file deleted: %s",

                safe_filename,

            )

    return {

        "filename": safe_filename,

        "transcription": text,

    }