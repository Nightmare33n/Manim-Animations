import pytest


@pytest.fixture(autouse=True)
def _no_voice(monkeypatch):
    """Los tests nunca generan voz (no llaman a servicios TTS externos)."""
    monkeypatch.setenv("ANIMKIT_VOICE", "none")
