import json
import subprocess
from pathlib import Path

from app.core.logger import logger


def get_audio_metadata(file_path: Path) -> dict:
    """
    Extract metadata from an audio file using FFprobe.
    """

    command = [
        "ffprobe",
        "-v", "error",
        "-show_streams",
        "-show_format",
        "-of", "json",
        str(file_path),
    ]

    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            check=True,
            timeout=15,
        )

        return json.loads(result.stdout)

    except subprocess.TimeoutExpired:
        logger.warning(
            "FFprobe timed out for file: %s",
            file_path,
        )
        raise

    except subprocess.CalledProcessError:
        logger.warning(
            "FFprobe failed for file: %s",
            file_path,
        )
        raise


def has_audio_stream(metadata: dict) -> bool:
    """
    Check whether the file contains at least one audio stream.
    """

    streams = metadata.get("streams", [])

    return any(
        stream.get("codec_type") == "audio"
        for stream in streams
    )


def validate_audio_file(file_path: Path) -> bool:
    """
    Validate an audio file using FFprobe.
    """

    try:
        metadata = get_audio_metadata(file_path)

        if not has_audio_stream(metadata):
            logger.warning(
                "No audio stream found in file: %s",
                file_path,
            )
            return False

        return True

    except (
        subprocess.TimeoutExpired,
        subprocess.CalledProcessError,
        json.JSONDecodeError,
        OSError,
    ):
        logger.warning(
            "Audio validation failed for file: %s",
            file_path,
        )
        return False
