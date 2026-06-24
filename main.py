"""
Voice Agent - main server.

Pipeline:
  1. Browser records audio (mic) -> sends to /api/voice
  2. Whisper (local) transcribes audio -> text
  3. Ollama (local LLM) generates a response
  4. edge-tts generates speech audio for the response
  5. Server returns {transcript, reply_text, audio_url} to browser

Everything runs locally except edge-tts, which uses Microsoft's free
text-to-speech endpoint (no key needed) for natural-sounding voices.
If you want a 100% offline TTS fallback, see tts.py for pyttsx3 notes.
"""

import os
import uuid
import logging
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

from stt import transcribe_audio
from llm import ask_local_llm
from tts import synthesize_speech

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("voice-agent")

APP_DIR = Path(__file__).parent
AUDIO_OUT_DIR = APP_DIR / "audio_out"
AUDIO_OUT_DIR.mkdir(exist_ok=True)

app = FastAPI(title="Voice Agent")

# Allow access from phone/browser on the same network
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve the simple frontend (index.html, app.js)
app.mount("/static", StaticFiles(directory=str(APP_DIR / "static")), name="static")


@app.get("/")
def serve_index():
    return FileResponse(str(APP_DIR / "static" / "index.html"))


@app.post("/api/voice")
async def voice_command(file: UploadFile = File(...)):
    """
    Accepts an audio recording, runs the full pipeline, and returns
    the transcript, the LLM's reply text, and a URL to the spoken reply.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="No audio file provided")

    # Save uploaded audio to a temp path
    tmp_in = AUDIO_OUT_DIR / f"in_{uuid.uuid4().hex}.webm"
    try:
        contents = await file.read()
        tmp_in.write_bytes(contents)

        # 1. Speech -> text
        transcript = transcribe_audio(str(tmp_in))
        if not transcript.strip():
            return JSONResponse(
                {"error": "Could not hear anything. Try again."}, status_code=200
            )
        log.info(f"Transcript: {transcript}")

        # 2. Text -> LLM reply
        reply_text = ask_local_llm(transcript)
        log.info(f"Reply: {reply_text}")

        # 3. Reply -> speech
        out_filename = f"out_{uuid.uuid4().hex}.mp3"
        out_path = AUDIO_OUT_DIR / out_filename
        await synthesize_speech(reply_text, str(out_path))

        return {
            "transcript": transcript,
            "reply_text": reply_text,
            "audio_url": f"/api/audio/{out_filename}",
        }
    finally:
        if tmp_in.exists():
            tmp_in.unlink()


@app.get("/api/audio/{filename}")
def get_audio(filename: str):
    path = AUDIO_OUT_DIR / filename
    if not path.exists():
        raise HTTPException(status_code=404, detail="Audio not found")
    return FileResponse(str(path), media_type="audio/mpeg")


@app.get("/api/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn

    # host="0.0.0.0" so your phone can reach it over Wi-Fi
    uvicorn.run(app, host="0.0.0.0", port=8000)
