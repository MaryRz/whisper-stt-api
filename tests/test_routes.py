from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app
from app.storage.storage_service import UploadTooLargeError

client = TestClient(
    app,
    raise_server_exceptions=False,
)


def test_health():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "status": "running"
    }


@patch("app.api.routes.validate_audio_file")
@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.save_uploaded_file")
@patch("app.api.routes.delete_uploaded_file")
@patch("app.api.routes.generate_safe_filename")
def test_transcribe_success(
    mock_filename,
    mock_delete,
    mock_save,
    mock_transcribe,
    mock_validate,
):
    mock_filename.return_value = "test-audio.wav"
    mock_transcribe.return_value = "Hello World"
    mock_validate.return_value = True

    response = client.post(
        "/transcribe",
        files={
            "file": (
                "audio.wav",
                b"fake audio content",
                "audio/wav",
            )
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "filename": "test-audio.wav",
        "transcription": "Hello World",
    }

    mock_validate.assert_called_once()
    mock_save.assert_called_once()
    mock_transcribe.assert_called_once()
    mock_delete.assert_called_once()


@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.save_uploaded_file")
def test_transcribe_invalid_file(
    mock_save,
    mock_transcribe,
):
    response = client.post(
        "/transcribe",
        files={
            "file": (
                "document.txt",
                b"this is not an audio file",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400

    assert response.json() == {
        "detail": "Unsupported audio format."
    }

    mock_save.assert_not_called()
    mock_transcribe.assert_not_called()

@patch("app.api.routes.validate_audio_file")
@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.delete_uploaded_file")
@patch("app.api.routes.save_uploaded_file")
@patch("app.api.routes.generate_safe_filename")
def test_transcribe_failure_cleanup(
    mock_filename,
    mock_save,
    mock_delete,
    mock_transcribe,
    mock_validate,
):
    mock_filename.return_value = "test-audio.wav"
    mock_validate.return_value = True

    mock_transcribe.side_effect = RuntimeError(
        "Whisper processing failed"
    )

    response = client.post(
        "/transcribe",
        files={
            "file": (
                "audio.wav",
                b"fake audio content",
                "audio/wav",
            )
        },
    )

    assert response.status_code == 500

    assert response.json() == {
        "detail": "An unexpected error occurred."
    }

    mock_save.assert_called_once()
    mock_transcribe.assert_called_once()
    mock_delete.assert_called_once()

@patch("app.api.routes.validate_audio_file")
@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.delete_uploaded_file")
@patch("app.api.routes.save_uploaded_file")
@patch("app.api.routes.generate_safe_filename")
def test_transcribe_success_cleanup_failure(
    mock_filename,
    mock_save,
    mock_delete,
    mock_transcribe,
    mock_validate,
):
    mock_filename.return_value = "test-audio.wav"
    mock_transcribe.return_value = "Hello World"
    mock_validate.return_value = True

    mock_delete.side_effect = PermissionError(
        "Permission denied"
    )

    response = client.post(
        "/transcribe",
        files={
            "file": (
                "audio.wav",
                b"fake audio content",
                "audio/wav",
            )
        },
    )

    assert response.status_code == 200

    assert response.json() == {
        "filename": "test-audio.wav",
        "transcription": "Hello World",
    }

    mock_save.assert_called_once()
    mock_transcribe.assert_called_once()
    mock_delete.assert_called_once()

def test_transcribe_file_too_large():
    with patch(
        "app.api.routes.save_uploaded_file",
        side_effect=UploadTooLargeError(
            "Uploaded file exceeds the maximum allowed size."
        ),
    ):
        response = client.post(
            "/transcribe",
            files={
                "file": (
                    "test.wav",
                    b"fake audio content",
                    "audio/wav",
                )
            },
        )

    assert response.status_code == 413
    assert response.json() == {
        "detail": "Uploaded file exceeds the maximum allowed size (25 MB)."
    }


@patch("app.api.routes.validate_audio_file")
@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.delete_uploaded_file")
@patch("app.api.routes.save_uploaded_file")
@patch("app.api.routes.generate_safe_filename")
def test_transcribe_rejects_invalid_audio_content(
    mock_filename,
    mock_save,
    mock_delete,
    mock_transcribe,
    mock_validate,
):
    mock_filename.return_value = "test-audio.wav"
    mock_validate.return_value = False

    response = client.post(
        "/transcribe",
        files={
            "file": (
                "audio.wav",
                b"this is not really audio",
                "audio/wav",
            )
        },
    )

    assert response.status_code == 400

    assert response.json() == {
        "detail": "Invalid or unsupported audio file."
    }

    mock_save.assert_called_once()
    mock_validate.assert_called_once()
    mock_transcribe.assert_not_called()
    mock_delete.assert_called_once()