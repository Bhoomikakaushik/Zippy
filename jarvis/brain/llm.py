"""Local LLM through Ollama, with short-term memory."""
import re

import ollama

from jarvis.audio.tts import say, speak
from jarvis.config import LLM_MODEL, MAX_HISTORY, SYSTEM_PROMPT

history = []


def clear_history():
    history.clear()


def warm_up():
    """Load the model into memory so the first answer isn't slow."""
    try:
        ollama.chat(model=LLM_MODEL,
                    messages=[{"role": "user", "content": "hi"}],
                    options={"num_predict": 1})
        print("LLM ready.")
    except Exception as e:
        print("LLM not reachable:", e)


def ask(text, mic):
    history.append({"role": "user", "content": text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-MAX_HISTORY:]
    try:
        stream = ollama.chat(model=LLM_MODEL, messages=messages, stream=True)
        full, buf = "", ""
        mic.stop()
        print("Jarvis: ", end="", flush=True)
        for chunk in stream:
            piece = chunk["message"]["content"]
            full += piece
            buf += piece
            print(piece, end="", flush=True)
            # speak sentence by sentence so the voice starts early
            while True:
                m = re.search(r"[.!?]\s", buf)
                if not m:
                    break
                sentence, buf = buf[: m.end()], buf[m.end():]
                say(sentence.strip())
        if buf.strip():
            say(buf.strip())
        print()
        mic.start()
        history.append({"role": "assistant", "content": full})
    except Exception as e:
        print("\nLLM error:", e)
        try:
            mic.start()
        except Exception:
            pass
        speak("My language model is offline. Please start Ollama.", mic)
