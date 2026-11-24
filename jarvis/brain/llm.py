"""Local LLM through Ollama, with short-term memory."""
import json
import re

import ollama

from jarvis.audio.tts import say, speak
from jarvis.config import HISTORY_FILE, LLM_MODEL, MAX_HISTORY, SYSTEM_PROMPT, LLM_TOOLS
from jarvis.brain import toolspecs

from jarvis.ui import server as ui
TOOL_NODES = {"weather": "weather", "news": "news", "wiki": "wikipedia"}


def load_history():
    """Read the saved conversation. A missing or damaged file means a fresh start."""
    try:
        with open(HISTORY_FILE, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return []
    return data[-MAX_HISTORY:] if isinstance(data, list) else []


def save_history():
    try:
        with open(HISTORY_FILE, "w", encoding="utf-8") as f:
            json.dump(history[-MAX_HISTORY:], f, indent=2)
    except OSError as e:
        print("[memory error]", e)


history = load_history()


def clear_history():
    history.clear()
    save_history()

def warm_up():
    """Load the model into memory so the first answer isn't slow."""
    try:
        ollama.chat(model=LLM_MODEL,
                    messages=[{"role": "user", "content": "hi"}],
                    options={"num_predict": 1})
        print("LLM ready.")
    except Exception as e:
        print("LLM not reachable:", e)


def text_call(text):
    """Some small models write a tool call as JSON text instead of using the tool channel.
    Returns (name, arguments) if text is exactly one such call, else None."""
    try:
        data = json.loads(text.strip())
    except ValueError:
        return None
    if isinstance(data, dict) and isinstance(data.get("name"), str):
        args = data.get("arguments", data.get("parameters"))
        return data["name"], args if isinstance(args, dict) else {}
    return None


def ask(text, mic):
    history.append({"role": "user", "content": text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-MAX_HISTORY:]
    try:
        stream = ollama.chat(model=LLM_MODEL, messages=messages, stream=True,
                             tools=toolspecs.SPECS if LLM_TOOLS else None)
        full, buf, calls = "", "", []
        mic.stop()
        print("Zippy: ", end="", flush=True)
        for chunk in stream:
            calls += chunk["message"].get("tool_calls") or []
            piece = chunk["message"]["content"]
            full += piece
            buf += piece
            print(piece, end="", flush=True)
            if full.lstrip().startswith("{"):        # probably a tool call written as text: do not speak yet
                continue
            # speak sentence by sentence so the voice starts early
            while True:
                m = re.search(r"[.!?]\s", buf)
                if not m:
                    break
                sentence, buf = buf[: m.end()], buf[m.end():]
                say(sentence.strip())
        guess = text_call(full) if full.lstrip().startswith("{") else None
        if calls:
            call = calls[0].function
            name, args = call.name, call.arguments
        elif guess:
            name, args = guess
        else:
            name = None
            if buf.strip():
                say(buf.strip())

        if name:
            if name in TOOL_NODES:
                ui.node(TOOL_NODES[name])
            result = toolspecs.run(name, args, text)
            if result is None:                       # invented tool: answer the question normally, without tools
                mic.start()
                history.pop()
                return ask_plain(text, mic)
            full = result
            print("\n" + full, end="", flush=True)
            say(full)
        print()
        mic.start()
        history.append({"role": "assistant", "content": full})
        save_history()
    except Exception as e:
        print("\nLLM error:", e)
        try:
            mic.start()
        except Exception:
            pass
        speak("My language model is offline. Please start Ollama.", mic)



def ask_plain(text, mic):
    """Same as ask(), but without tools. ask() falls back to this when the model invents a tool."""
    history.append({"role": "user", "content": text})
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history[-MAX_HISTORY:]
    try:
        stream = ollama.chat(model=LLM_MODEL, messages=messages, stream=True)
        full, buf = "", ""
        mic.stop()
        # print("Zippy: ", end="", flush=True)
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
        save_history()
    except Exception as e:
        print("\nLLM error:", e)
        try:
            mic.start()
        except Exception:
            pass
        speak("My language model is offline. Please start Ollama.", mic)