# """All settings, plus the voice-command data from commands.json."""
# import json
# import os

# ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# # ---------------- Audio ----------------
# SR, CHUNK = 16000, 1280            # 80 ms chunks (what openWakeWord expects)
# WAKE, THRESH = "hey_jarvis", 0.25
# SILENCE_SECS, MAX_SECS = 2.0, 12
# FOLLOWUP_SECS = 10                  # after a reply, keep listening this long without the wake word
# LANGUAGE = None                     # None = auto-detect
# WHISPER_SIZE = "small"

# # ---------------- Brain ----------------
# ONLINE_TOOLS = True                # False = fully offline mode (no weather/news/wiki)
# LLM_MODEL = "llama3.2:3b"          # fits a 4 GB GPU. Try "gemma3:1b" if slow
# LLM_THINK = None                  # qwen3 "thinks" before answering: slow, and it uses up num_predict. None = model default
# LLM_KEEP_ALIVE = "30m"            # keep the model loaded between questions (Ollama's default unloads it after 5 min)
# LLM_OPTIONS = {"num_ctx": 2048, "num_predict": 150}   # small context saves GPU memory; num_predict caps answer length
# MAX_HISTORY = 6                    # past messages the LLM remembers
# SYSTEM_PROMPT = (
#     "You are Jarvis, a friendly voice assistant. Your replies are spoken aloud, "
#     "so answer in one to three short sentences. Use plain text only: no markdown, "
#     "no lists, no emojis, no code blocks."
# )
# DEFAULT_CITY = "Indore"          # used when you just say "what's the weather"
# TIMEOUT = 8                        # seconds to wait for online tools
# VOLUME_STEP = 10                  # percent per "volume up/down" (Windows moves 2% per key press)
# CPU_SAMPLE_SECS = 0.5 
# DEBUG = False                      # prints mic level + wake score every 2 s. 

# with open(os.path.join(ROOT, "commands.json"), encoding="utf-8") as f:
#     COMMANDS = json.load(f)

"""All settings, plus the voice-command data from commands.json."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------------- Audio ----------------
SR, CHUNK = 16000, 1280            # 80 ms chunks (what openWakeWord expects)
WAKE, THRESH = "hey_jarvis", 0.35
SILENCE_SECS, MAX_SECS = 1.0, 8
FOLLOWUP_SECS = 6                  # after a reply, keep listening this long without the wake word
LANGUAGE = "en"                    # None = auto-detect
WHISPER_SIZE = "small"

# ---------------- Brain ----------------
ONLINE_TOOLS = True                # False = fully offline mode (no weather/news/wiki)
LLM_MODEL = "llama3.2:3b"          # no thinking phase. Try "gemma3:1b" if slow
LLM_THINK = None                   # None = model default. Only a model that can think and switch it off should use False (qwen3:4b ignored it)
LLM_KEEP_ALIVE = "30m"            # keep the model loaded between questions (Ollama's default unloads it after 5 min)
LLM_OPTIONS = {"num_ctx": 2048, "num_predict": 150}   # small context saves GPU memory; num_predict caps answer length
MAX_HISTORY = 6                    # past messages the LLM remembers
SYSTEM_PROMPT = (
    "You are Jarvis, a friendly voice assistant. Your replies are spoken aloud, "
    "so answer in one to three short sentences. Use plain text only: no markdown, "
    "no lists, no emojis, no code blocks." \
    "Answer directly from your own knowledge, including simple math. Only call a tool for weather, news, or looking up a person, place or thing. Never invent a tool."
)
DEFAULT_CITY = "Indore"          # used when you just say "what's the weather"
TIMEOUT = 8                        # seconds to wait for online tools
VOLUME_STEP = 10                   # percent per "volume up/down"
CPU_SAMPLE_SECS = 0.5              # how long CPU usage is measured when you ask for it
SCREENSHOT_DIR = os.path.join(ROOT, "screenshots")   # where "take a screenshot" saves its PNG files
NOTES_FILE = os.path.join(os.path.dirname(SCREENSHOT_DIR), "notes.txt")
LLM_TOOLS = True
DEBUG = True                       # prints mic level + wake score every 2 s. Set False for the demo

with open(os.path.join(ROOT, "commands.json"), encoding="utf-8") as f:
    COMMANDS = json.load(f)
