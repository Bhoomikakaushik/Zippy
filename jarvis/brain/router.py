"""Decides who answers: instant commands first, online tools second, local LLM last."""
import re

from jarvis.audio.tts import speak
from jarvis.brain import commands, llm, tools
from jarvis.config import ONLINE_TOOLS


def clean(text):
    text = re.sub(r"[^\w\s']", " ", text.lower()).replace("'", "")
    return re.sub(r"\s+", " ", text).strip()


def handle(text, mic, stt, silence_rms):
    """Answer one spoken command. Returns False to shut the assistant down."""
    cmd = clean(text)
    if not cmd:
        # speak("Sorry, I didn't catch that.", mic)
        return True
    result = commands.try_commands(cmd, mic, stt, silence_rms)
    if result is not None:
        return result

    if ONLINE_TOOLS:
        try:
            reply = tools.try_tools(cmd)
        except Exception as e:
            print("[tool error]", e)
            speak("I couldn't reach the internet for that.", mic)
            return True
        if reply:
            speak(reply, mic)
            return True

    llm.ask(text, mic)
    return True
