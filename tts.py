"""
Text-to-speech using edge-tts (free, natural-sounding voices,
uses Microsoft's public TTS endpoint - no API key needed).

If you want a fully offline fallback (no internet at all), swap this
out for pyttsx3:

    import pyttsx3
    def synthesize_speech_offline(text, out_path):
        engine = pyttsx3.init()
        engine.save_to_file(text, out_path)
        engine.runAndWait()

pyttsx3 voices sound more robotic but need zero network access.
"""

import logging
import edge_tts

log = logging.getLogger("voice-agent.tts")

VOICE = "en-US-AriaNeural"  # try "en-US-GuyNeural" or "en-GB-RyanNeural" too


async def synthesize_speech(text: str, out_path: str) -> None:
    """Generate an mp3 file from text using edge-tts."""
    communicate = edge_tts.Communicate(text, VOICE)
    await communicate.save(out_path)
