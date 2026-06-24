"""
Local LLM brain via Ollama (free, runs entirely on your machine).

Setup (one-time):
  1. Install Ollama: https://ollama.com/download
  2. Run:  ollama pull llama3.1
     (or a smaller/faster model like 'qwen2.5:7b' or 'phi3')
  3. Make sure 'ollama serve' is running (it usually auto-starts).

This module just calls Ollama's local HTTP API at localhost:11434.
No API key, no internet required after the model is downloaded.
"""

import logging
import requests

log = logging.getLogger("voice-agent.llm")

OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "llama3.1"  # change to whatever model you've pulled

SYSTEM_PROMPT = (
    "You are a helpful, concise voice assistant, like Siri or Alexa. "
    "The user is speaking to you out loud, and your reply will be read "
    "aloud by text-to-speech. Keep answers short, natural, and conversational "
    "(1-3 sentences unless the user asks for detail). Avoid lists, markdown, "
    "or symbols since they sound awkward when spoken."
)


def ask_local_llm(user_text: str) -> str:
    """Send the transcribed command to the local Ollama model and return its reply."""
    prompt = f"{SYSTEM_PROMPT}\n\nUser: {user_text}\nAssistant:"

    try:
        response = requests.post(
            OLLAMA_URL,
            json={"model": MODEL_NAME, "prompt": prompt, "stream": False},
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        return data.get("response", "").strip() or "Sorry, I didn't get a response."
    except requests.exceptions.ConnectionError:
        log.error("Could not reach Ollama. Is 'ollama serve' running?")
        return (
            "I can't reach my local AI model right now. "
            "Make sure Ollama is running on this computer."
        )
    except Exception as e:
        log.exception("LLM call failed")
        return f"Something went wrong talking to the model: {e}"
