
from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "status": "running"
    }


@patch("app.api.routes.transcribe_audio")
@patch("app.api.routes.save_uploaded_file")
@patch("app.api.routes.delete_uploaded_file")
@patch("app.api.routes.generate_safe_filename")
def test_transcribe_success(
    mock_filename,
    mock_delete,
    mock_save,
    mock_transcribe,
):
    mock_filename.return_value = "test-audio.wav"
    mock_transcribe.return_value = "Hello World"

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
