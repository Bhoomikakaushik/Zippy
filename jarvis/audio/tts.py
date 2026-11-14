"""Text to speech with pyttsx3."""
import pyttsx3


def say(text):
    """Speak text. A fresh engine every time, because a reused pyttsx3 engine
    often goes silent on Windows after the first call."""
    try:
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)
        engine.setProperty("volume", 1.0)
        engine.say(text)
        engine.runAndWait()
        engine.stop()
    except Exception as e:
        print("[TTS error]", e)


def speak(text, mic):
    """Speak text. The mic is paused so Jarvis doesn't hear himself."""
    print("Jarvis:", text)
    mic.stop()
    say(text)
    mic.start()
