from unittest.mock import patch

from app.services.whisper_service import transcribe_audio


@patch("app.services.whisper_service.model")
def test_transcribe_audio_success(mock_model):

    mock_model.transcribe.return_value = {
        "text": "Hello World"
    }

    result = transcribe_audio(
        "dummy.wav"
    )

    assert result == "Hello World"