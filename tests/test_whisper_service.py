from unittest.mock import patch

import pytest

from app.services.whisper_service import transcribe_audio


@patch("app.services.whisper_service.model")
def test_transcribe_audio_success(mock_model):

    mock_model.transcribe.return_value = {
        "text": "Hello World"
    }

    result = transcribe_audio("dummy.wav")

    assert result == "Hello World"


@patch("app.services.whisper_service.model")
def test_transcribe_audio_failure(mock_model):

    mock_model.transcribe.side_effect = Exception(
        "Model failed"
    )

    with pytest.raises(Exception):
        transcribe_audio("dummy.wav")