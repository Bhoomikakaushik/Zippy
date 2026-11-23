"""Instant offline commands defined in commands.json (apps, websites, search, time, date ...)."""
import datetime
import re
import subprocess
import urllib.parse
import webbrowser

from jarvis.audio.tts import speak
from jarvis.brain import llm, volume, sysinfo, timers, screenshot, notes, files
from jarvis.config import COMMANDS


def has_phrase(cmd, phrase):
    return re.search(r"\b" + re.escape(phrase) + r"\b", cmd) is not None


def open_target(name, mic):
    """Open an app or website, but ONLY if it is whitelisted in commands.json."""
    name = name.strip()
    if name in COMMANDS["apps"]:
        speak(f"Opening {name}.", mic)
        subprocess.Popen(f'start "" {COMMANDS["apps"][name]}', shell=True)
    elif name in COMMANDS["websites"]:
        speak(f"Opening {name}.", mic)
        webbrowser.open(COMMANDS["websites"][name])
    else:
        speak(f"I don't know how to open {name}. You can add it to commands.json.", mic)


def try_commands(cmd, mic,stt, silence_rms, raw = None):
    """Return None if no command matched, else True/False (keep running?)."""
    # 1) timers and reminders (before "start", so "start a timer" is not "open")
    reply = timers.handle(cmd)
    if reply:
        speak(reply, mic)
        return True

    # files: open, move, copy, rename, delete (before "open", so "open budget" can be a file)
    if files.handle(cmd, mic, stt, silence_rms):
        return True

    # 1) "open <app/site>"
    m = re.match(r"^(open|launch|start) (.+)$", cmd)
    if m:
        open_target(m.group(2), mic)
        return True

    reply = notes.handle(raw or cmd)
    if reply:
        speak(reply, mic)
        return True

    
    # 2) "search for ...", "play ..."
    for prefix, url in COMMANDS["prefixes"].items():
        m = re.match(rf"^{re.escape(prefix)}( for)? (.+)$", cmd)
        if m:
            q = m.group(2)
            speak(f"{prefix.capitalize()}: {q}.", mic)
            webbrowser.open(url.format(q=urllib.parse.quote(q)))
            return True

    # 3) volume: up, down, mute, unmute
    level = volume.set_level(cmd)
    if level:
        speak(level, mic)
        return True
    for action, phrases in COMMANDS["volume"].items():
        if any(has_phrase(cmd, p) for p in phrases):
            speak(volume.change(action), mic)
            return True

    # 4) system info: battery, cpu, ram, status
    for topic, phrases in COMMANDS["system"].items():
        if any(has_phrase(cmd, p) for p in phrases):
            speak(sysinfo.report(topic), mic)
            return True

    # screenshot
    if cmd in COMMANDS["screenshot"]:
        speak(screenshot.take(), mic)
        return True


    # 5) fixed intents with reply templates (time, date, name, exit ...)
    now = datetime.datetime.now()
    for intent in COMMANDS["intents"]:
        if any(has_phrase(cmd, k) for k in intent["keywords"]):
            reply = intent["reply"].format(
                time=now.strftime("%I:%M %p").lstrip("0"),
                date=now.strftime("%A, %d %B %Y"),
            )
            if intent.get("clear_memory"):
                llm.clear_history()
            speak(reply, mic)
            return not intent.get("exit", False)
    return None