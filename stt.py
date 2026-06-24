"""
Speech-to-text using faster-whisper (local, free, no API key).

The model downloads once (a few hundred MB) on first run and is cached
locally afterwards. "base" is a good speed/accuracy tradeoff for a
voice assistant on a laptop CPU. Use "small" or "medium" for better
accuracy if you have a decent GPU, or "tiny" for max speed on weak hardware.
"""

import logging
from functools import lru_cache

from faster_whisper import WhisperModel

log = logging.getLogger("voice-agent.stt")

WHISPER_MODEL_SIZE = "base"  # tiny | base | small | medium | large-v3


@lru_cache(maxsize=1)
def _get_model() -> WhisperModel:
    log.info(f"Loading Whisper model '{WHISPER_MODEL_SIZE}' (first run downloads it)...")
    # compute_type="int8" keeps it fast and light on CPU-only machines
    return WhisperModel(WHISPER_MODEL_SIZE, device="cpu", compute_type="int8")


def transcribe_audio(audio_path: str) -> str:
    """Transcribe an audio file to text using local Whisper."""
    model = _get_model()
    segments, _info = model.transcribe(audio_path, beam_size=5)
    text = " ".join(segment.text.strip() for segment in segments)
    return text.strip()
