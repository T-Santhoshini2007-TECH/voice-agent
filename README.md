# Voice Agent

A free, fully local voice assistant — like Siri, but it runs entirely on your
own computer. Talk to it, it transcribes you (Whisper), thinks with a local
LLM (Ollama), and talks back (edge-tts). No API keys, no cloud bills.

Works from your computer's browser **and** from your phone's browser, as
long as they're on the same Wi-Fi network.

## How it works

```
Your voice  -->  Whisper (local STT)  -->  Ollama (local LLM)  -->  edge-tts (speech)  -->  Your speakers
   (mic)          stt.py                     llm.py                  tts.py
```

All of this is served by a small FastAPI app (`main.py`) with a simple
press-and-hold-to-talk web page (`static/`).

## 1. Install prerequisites

**Python 3.10+** and **Ollama**:

- Install Ollama from https://ollama.com/download
- Pull a model (pick one that fits your machine):
  ```bash
  ollama pull llama3.1      # solid all-rounder, ~4.7GB
  # or, for a lighter/faster machine:
  ollama pull qwen2.5:7b
  ollama pull phi3
  ```
- Make sure Ollama is running (it usually starts automatically; otherwise run `ollama serve`).

## 2. Install Python dependencies

```bash
cd voice-agent
python3 -m venv .venv
source .venv/bin/activate      # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

The first run will also download the Whisper model (a few hundred MB) —
this happens automatically and is cached after that.

## 3. Run it

```bash
python main.py
```

You'll see something like:
```
Uvicorn running on http://0.0.0.0:8000
```

- **On your computer:** open http://localhost:8000
- **On your phone:** find your computer's local IP (e.g. `192.168.1.42`,
  run `ipconfig` on Windows or `ifconfig`/`ip a` on Mac/Linux to find it),
  then open `http://<that-ip>:8000` in your phone's browser. Your phone
  and computer must be on the same Wi-Fi network.

## 4. Use it

Hold the button, speak your command, release. The agent transcribes what
you said, thinks about it with the local LLM, and replies out loud plus
on-screen.

## Configuration

- **Change the LLM model:** edit `MODEL_NAME` in `llm.py` to any model
  you've pulled with `ollama pull <model>`.
- **Change the Whisper size/accuracy:** edit `WHISPER_MODEL_SIZE` in
  `stt.py` (`tiny`, `base`, `small`, `medium`, `large-v3` — bigger is
  slower but more accurate).
- **Change the voice:** edit `VOICE` in `tts.py`. Run
  `edge-tts --list-voices` to see all available voices/accents.
- **Personality/behavior:** edit `SYSTEM_PROMPT` in `llm.py`.

## Project structure

```
voice-agent/
├── main.py           FastAPI server — wires STT -> LLM -> TTS together
├── stt.py            Speech-to-text (faster-whisper, local)
├── llm.py            Talks to your local Ollama model
├── tts.py            Text-to-speech (edge-tts)
├── static/
│   ├── index.html    The voice UI
│   ├── style.css      Styling
│   └── app.js          Mic recording + API calls
├── requirements.txt
└── audio_out/        Temporary generated audio (gitignored)
```

## Notes & next steps

- This is **press-to-talk**, not always-listening with a wake word
  ("Hey Siri" style). Always-on wake-word detection needs a persistent
  audio stream and a lightweight wake-word model (e.g. `openWakeWord` or
  `Porcupine`) — a good next addition if you want hands-free use.
- For 100% offline TTS (no network call to Microsoft's edge-tts endpoint
  at all), swap `tts.py` for `pyttsx3` — see the comment at the top of
  that file.
- To make this reachable outside your home Wi-Fi (e.g. from anywhere),
  you'd need to deploy `main.py` to a server and run Ollama there too,
  or point `llm.py` at a hosted model API instead.
