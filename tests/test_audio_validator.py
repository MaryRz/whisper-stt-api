from pathlib import Path
from unittest.mock import patch

from app.services.audio_validator import (
    has_audio_stream,
    validate_audio_file,
)


def test_has_audio_stream_returns_true():
    metadata = {
        "streams": [
            {
                "codec_type": "audio",
                "codec_name": "pcm_s16le",
            }
        ]
    }

    assert has_audio_stream(metadata) is True


def test_has_audio_stream_returns_false():
    metadata = {
        "streams": [
            {
                "codec_type": "video",
                "codec_name": "h264",
            }
        ]
    }

    assert has_audio_stream(metadata) is False


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_true(mock_metadata):
    mock_metadata.return_value = {
        "streams": [
            {
                "codec_type": "audio",
                "codec_name": "pcm_s16le",
            }
        ]
    }

    result = validate_audio_file(Path("test.wav"))

    assert result is True
    mock_metadata.assert_called_once_with(Path("test.wav"))


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_false_without_audio(mock_metadata):
    mock_metadata.return_value = {
        "streams": [
            {
                "codec_type": "video",
                "codec_name": "h264",
            }
        ]
    }

    result = validate_audio_file(Path("test.mp4"))

    assert result is False
    mock_metadata.assert_called_once_with(Path("test.mp4"))


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_false_on_ffprobe_error(mock_metadata):
    import subprocess

    mock_metadata.side_effect = subprocess.CalledProcessError(
        returncode=1,
        cmd="ffprobe",
    )

    result = validate_audio_file(Path("broken.wav"))

    assert result is False


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_false_on_timeout(mock_metadata):
    import subprocess

    mock_metadata.side_effect = subprocess.TimeoutExpired(
        cmd="ffprobe",
        timeout=15,
    )

    result = validate_audio_file(Path("slow.wav"))

    assert result is False


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_false_on_invalid_json(mock_metadata):
    import json

    mock_metadata.side_effect = json.JSONDecodeError(
        "Invalid JSON",
        "invalid",
        0,
    )

    result = validate_audio_file(Path("invalid.wav"))

    assert result is False


@patch("app.services.audio_validator.get_audio_metadata")
def test_validate_audio_file_returns_false_when_ffprobe_not_found(mock_metadata):
    mock_metadata.side_effect = FileNotFoundError(
        "ffprobe executable not found"
    )

    result = validate_audio_file(Path("test.wav"))

    assert result is False
