import threading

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


def test_transcribe_audio_is_thread_safe():

    active_calls = 0
    max_active_calls = 0
    total_calls = 0

    counter_lock = threading.Lock()
    start_event = threading.Event()
    first_entered = threading.Event()
    second_entered = threading.Event()
    release_first = threading.Event()

    ready_events = [
        threading.Event(),
        threading.Event(),
    ]

    thread_errors = []
    results = []

    def mock_transcribe(file_path):

        nonlocal active_calls, max_active_calls, total_calls

        with counter_lock:
            total_calls += 1
            call_number = total_calls

            active_calls += 1
            max_active_calls = max(
                max_active_calls,
                active_calls,
            )

        try:
            if call_number == 1:
                first_entered.set()
                release_first.wait(timeout=5)
            else:
                second_entered.set()

            return {"text": "Hello World"}

        finally:
            with counter_lock:
                active_calls -= 1

    def worker(index):

        ready_events[index].set()
        start_event.wait(timeout=5)

        try:
            result = transcribe_audio(f"audio_{index}.wav")
            results.append(result)

        except Exception as exc:
            thread_errors.append(exc)

    with patch(
        "app.services.whisper_service.model.transcribe",
        side_effect=mock_transcribe,
    ):

        threads = [
            threading.Thread(target=worker, args=(i,))
            for i in range(2)
        ]

        for thread in threads:
            thread.start()

        both_ready = all(
            event.wait(timeout=2)
            for event in ready_events
        )

        start_event.set()

        first_started = first_entered.wait(timeout=2)

        second_entered_early = (
            second_entered.wait(timeout=0.2)
            if first_started
            else False
        )

        release_first.set()

        for thread in threads:
            thread.join(timeout=5)

    assert both_ready
    assert first_started
    assert not second_entered_early
    assert all(not thread.is_alive() for thread in threads)
    assert not thread_errors
    assert len(results) == 2
    assert max_active_calls == 1