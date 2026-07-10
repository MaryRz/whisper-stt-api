import time
import whisper

from app.core.logger import logger

logger.info("Loading Whisper model...")

model = whisper.load_model("base")

logger.info("Whisper model loaded successfully.")


def transcribe_audio(file_path: str) -> str:
    """
    Transcribe an audio file using Whisper.
    """
    logger.info(
        "Transcription completed: file=%s duration=%.2fs",
        file_path,
        elapsed_time,
    )

    start_time = time.perf_counter()

    try:
        result = model.transcribe(file_path)

        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            "Transcription failed: file=%s duration=%.2fs",
            file_path,
            elapsed_time,
        )

        return result["text"]

    except Exception:
        elapsed_time = time.perf_counter() - start_time

        logger.exception(
            "Whisper transcription failed after %.2f seconds.",
            elapsed_time,
        )

        raise