"""Text to speech with pyttsx3."""
import pyttsx3

from jarvis.ui import server as ui


def say(text):
    """Speak text. A fresh engine every time, because a reused pyttsx3 engine
    often goes silent on Windows after the first call."""
    ui.send("say", text=text)
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print("[TTS error]", e)
    ui.send("say_end")


def speak(text, mic):
    """Speak text. The mic is paused so Zippy doesn't hear himself."""
    print("Zippy:", text)
    mic.stop()
    say(text)
    mic.start()