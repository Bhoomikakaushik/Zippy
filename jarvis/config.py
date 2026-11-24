"""All settings, plus the voice-command data from commands.json."""
import json
import os
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- Audio ----------------
SR, CHUNK = 16000, 1280            # 80 ms chunks (what openWakeWord expects)
WAKE = str(Path(__file__).resolve().parent / "models" / "hey_zippie.onnx")
THRESH = 0.6                       # THRESH = wake score needed to trigger. Lower = triggers more easily
SILENCE_SECS, MAX_SECS = 1.0, 8    # a command ends after this much silence, or at this length
FOLLOWUP_SECS = 10                  # after a reply, keep listening this long without the wake word
LANGUAGE = "en"                    # None = auto-detect
WHISPER_SIZE = "small"

# ---------------- Brain ----------------
ONLINE_TOOLS = True                # False = fully offline mode (no weather/news/wiki)
LLM_MODEL = "llama3.2:3b"          # no thinking phase. Try "gemma3:1b" if slow
LLM_TOOLS = True
LLM_THINK = None                   # None = model default
LLM_KEEP_ALIVE = "30m"             # keep the model loaded between questions
LLM_OPTIONS = {"num_ctx": 2048, "num_predict": 150}   # small context saves GPU memory; num_predict caps answer length
MAX_HISTORY = 6                    # past messages the LLM remembers
SYSTEM_PROMPT = ( 
    "You are Zippy, a friendly voice assistant. Your replies are spoken aloud, "
    "so answer in one to three short sentences. Use plain text only: no markdown, "
    "no lists, no emojis, no code blocks. "
    "Answer directly from your own knowledge, including simple math. "
    "Only call a tool for weather, news, or looking up a public person, place or thing. "
    "Never call a tool for questions about the user, such as their favourite things, name or plans. "
    "If the user asks about themselves and you were not told the answer earlier in this conversation, "
    "say you don't know and ask them to tell you. Never invent a tool."
)
DEFAULT_CITY = "Indore"            # used when you just say "what's the weather"
TIMEOUT = 8                        # seconds to wait for online tools

# ---------------- System features ----------------
VOLUME_STEP = 10                   # percent per "volume up/down"
CPU_SAMPLE_SECS = 0.5              # how long CPU usage is measured when you ask for it
SCREENSHOT_DIR = r"C:\Users\bhoom\OneDrive\Pictures\Screenshots 1"   # where "take a screenshot" saves its PNG files
NOTES_FILE = os.path.join(ROOT, "notes.txt")

HISTORY_FILE = os.path.join(ROOT, "memory.json")     # conversation memory saved between runs

# ---------------- File manager ----------------
FILE_FOLDERS = {                   # folders Zippy may search (with subfolders) and use as move/copy destinations
    "downloads": r"C:\Users\bhoom\Downloads",
    "notes": r"C:\Users\bhoom\Notes",
    "desktop": r"C:\Users\bhoom\OneDrive\Desktop",
}
FILE_SKIP = {"__pycache__", "node_modules"}   # folders never searched (hidden folders like .venv are always skipped)
FILE_MATCHES = 5                   # most matches read out when a name fits several files
FILE_FUZZY = 0.7                   # how close a misheard word or name must be to count (0 to 1). Lower = more forgiving
FILE_REPLY_WAIT = 6                # seconds to wait for your number or yes/no

DEBUG = True                       # prints mic level + peak wake score every 2 s. Set False for the demo

WEB_DIR = os.path.join(ROOT, "web")  # the 3D interface page
UI_PORT = 8765                     # the interface opens at http://localhost:8765
UI_OPEN_BROWSER = True             # open the interface in your browser when Jarvis starts

with open(os.path.join(ROOT, "commands.json"), encoding="utf-8") as f:
    COMMANDS = json.load(f)