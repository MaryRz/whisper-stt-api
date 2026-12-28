from pathlib import Path
from io import BytesIO
from unittest.mock import MagicMock, patch

from app.storage.storage_service import UploadTooLargeError

import pytest

from app.storage.storage_service import (
    save_uploaded_file,
    delete_uploaded_file,
)


def test_save_uploaded_file_failure_cleanup(tmp_path):
    destination = tmp_path / "test-audio.wav"

    mock_file = MagicMock()
    mock_file.file.read.side_effect = [
        b"partial data",
        RuntimeError("Read failed"),
    ]

    with pytest.raises(
        RuntimeError,
        match="Read failed",
    ):
        save_uploaded_file(
            file=mock_file,
            destination=destination,
            max_size=1024,
        )

    assert not destination.exists()


def test_save_uploaded_file_success(tmp_path):
    destination = tmp_path / "test-audio.wav"

    content = b"fake audio content"

    mock_file = MagicMock()
    mock_file.file = BytesIO(content)

    result = save_uploaded_file(
        file=mock_file,
        destination=destination,
        max_size=1024,
    )

    assert result == destination
    assert destination.exists()
    assert destination.read_bytes() == content

def test_delete_uploaded_file_success(tmp_path):
    file_path = tmp_path / "test-audio.wav"

    file_path.write_bytes(b"fake audio content")

    assert file_path.exists()

    delete_uploaded_file(file_path)

    assert not file_path.exists()

def test_delete_uploaded_file_not_found(tmp_path):
    file_path = tmp_path / "missing-audio.wav"

    delete_uploaded_file(file_path)

    assert not file_path.exists()

def test_delete_uploaded_file_failure(tmp_path):
    file_path = tmp_path / "test.wav"
    file_path.write_bytes(b"audio data")

    with patch.object(
        Path,
        "unlink",
        side_effect=PermissionError("Permission denied"),
    ):
        with pytest.raises(PermissionError):
            delete_uploaded_file(file_path)


def test_save_uploaded_file_exact_max_size(tmp_path):
    destination = tmp_path / "test-audio.wav"

    content = b"12345"

    mock_file = MagicMock()
    mock_file.file = BytesIO(content)

    result = save_uploaded_file(
        file=mock_file,
        destination=destination,
        max_size=5,
    )

    assert result == destination
    assert destination.read_bytes() == content


def test_save_uploaded_file_exceeds_max_size(tmp_path):
    destination = tmp_path / "test-audio.wav"

    content = b"123456"

    mock_file = MagicMock()
    mock_file.file = BytesIO(content)

    with pytest.raises(UploadTooLargeError):
        save_uploaded_file(
            file=mock_file,
            destination=destination,
            max_size=5,
        )

    assert not destination.exists()