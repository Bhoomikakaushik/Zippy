"""Voice file manager: open, move, copy, rename and delete files and folders in FILE_FOLDERS."""
import difflib
import os
import re
import shutil
from jarvis.ui import server as ui
from send2trash import send2trash

from jarvis.audio.mic import record_command
from jarvis.audio.tts import speak
from jarvis.config import (COMMANDS, FILE_FOLDERS, FILE_FUZZY, FILE_MATCHES,
                           FILE_REPLY_WAIT, FILE_SKIP, ROOT, SR)

import numpy as np

SEP = r"\s(?:to|too|two|into)\s"      # Whisper often writes "to" as "two" or "too"
OPEN = re.compile(r"^open (?:(file|folder) )?(.+)$")
MOVE = re.compile(rf"^move (?:(file|folder) )?(.+){SEP}(.+)$")
COPY = re.compile(rf"^copy (?:(file|folder) )?(.+){SEP}(.+)$")
RENAME = re.compile(rf"^rename (?:(file|folder) )?(.+){SEP}(.+)$")
DELETE = re.compile(r"^delete (?:(file|folder) )?(.+)$")

NUMBERS = {"1": 1, "one": 1, "won": 1, "first": 1, "2": 2, "two": 2, "second": 2,
           "3": 3, "three": 3, "third": 3, "4": 4, "four": 4, "fourth": 4,
           "5": 5, "five": 5, "fifth": 5}
SOUNDALIKE = {"to": 2, "too": 2, "for": 4}     # only trusted when it is the only word you said
YES = {"yes", "yeah", "yep"}
FILLER = {"the", "my", "a", "an", "called", "named", "folder", "directory"}
PROTECTED = "I won't change that, it is part of my own project."


def norm(text):
    return re.sub(r"[\W_]+", " ", text.lower()).strip()


def protected(path):
    """True for the Zippy project folder, everything inside it, and every folder that contains it."""
    p, r = os.path.normcase(os.path.abspath(path)), os.path.normcase(ROOT)
    return p == r or p.startswith(r + os.sep) or r.startswith(p + os.sep)


def similar(a, b):
    """Closeness of two strings from 0 to 1; anything below FILE_FUZZY counts as 0."""
    s = difflib.SequenceMatcher(None, a, b)
    if s.real_quick_ratio() < FILE_FUZZY or s.quick_ratio() < FILE_FUZZY:
        return 0.0
    ratio = s.ratio()
    return ratio if ratio >= FILE_FUZZY else 0.0


def parse(query, extensions):
    """Split a spoken name into its words and an optional extension ("dot pdf" or "p d f")."""
    words = [w for w in norm(query).split() if w not in FILLER]
    tail = len(words)
    while tail and len(words[tail - 1]) == 1:
        tail -= 1
    if len(words) - tail > 1:
        words[tail:] = ["".join(words[tail:])]
    ext = None
    if len(words) > 1 and words[-1] in extensions:
        ext = words.pop()
        if words[-1] == "dot":
            words.pop()
    return words, ext


def score(words, path):
    """How well a path's name fits the spoken words (1.0 = every word found exactly)."""
    name = norm(os.path.splitext(os.path.basename(path))[0]).split()
    per_word = sum(max((similar(w, n) for n in name), default=0.0) for w in words) / len(words)
    return max(per_word, similar("".join(words), "".join(name)))


def find(query, kind):
    """Search FILE_FOLDERS and their subfolders. kind is "file", "folder" or None (both)."""
    items, extensions = [], set()
    for base in FILE_FOLDERS.values():
        for folder, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in FILE_SKIP and not d.startswith(".")]
            extensions.update(os.path.splitext(f)[1][1:].lower() for f in files)
            names = (dirs if kind != "file" else []) + (files if kind != "folder" else [])
            items += [os.path.join(folder, n) for n in names if not n.startswith(".")]
    words, ext = parse(query, extensions)
    if not words:
        return []
    ranked = sorted(((score(words, p), p) for p in items
                     if not ext or os.path.splitext(p)[1][1:].lower() == ext),
                    key=lambda sp: (-sp[0], len(norm(os.path.basename(sp[1])).split())))
    ranked = [sp for sp in ranked if sp[0] >= FILE_FUZZY]
    if ranked and ranked[0][0] == 1.0:
        ranked = [sp for sp in ranked if sp[0] == 1.0]
    return [p for _, p in ranked[:FILE_MATCHES]]


def folder_for(target):
    """Match a spoken destination ("the desktop folder", "download") to a FILE_FOLDERS name."""
    name = "".join(w for w in norm(target).split() if w not in FILLER)
    hit = difflib.get_close_matches(name, list(FILE_FOLDERS), 1, FILE_FUZZY)
    return hit[0] if hit else None


def listen(mic, stt, silence_rms):
    """Record a short spoken reply and return its words (empty list if you said nothing)."""
    audio = record_command(mic, silence_rms, FILE_REPLY_WAIT)
    if audio is None:
        print("[files] heard nothing")
        return []
    pad = np.zeros(SR // 2, dtype=np.float32)        # silence around a one-word reply helps Whisper
    words = norm(stt.transcribe(np.concatenate([pad, audio, pad]))).split()
    print("[files] heard:", words)
    return words


def pick(words):
    """Return the number you said ("two", "number 2", "the second one"), or None."""
    for w in words:
        if w in NUMBERS:
            return NUMBERS[w]
    return SOUNDALIKE.get(words[0]) if len(words) == 1 else None


def choose(matches, what, mic, stt, silence_rms):
    """Return the one path to act on, asking for a number when several match. None = nothing to do."""
    ui.node("files")
    if not matches:
        speak(f"I couldn't find {what}.", mic)
        return None
    if len(matches) == 1:
        return matches[0]
    listing = ". ".join(f"{i}, {os.path.basename(p)} in {os.path.basename(os.path.dirname(p))}"
                        for i, p in enumerate(matches, 1))
    speak(f"I found {len(matches)} matches. {listing}. Say a number.", mic)
    number = pick(listen(mic, stt, silence_rms))
    if number is None or number > len(matches):
        speak("I didn't catch a number. Cancelled.", mic)
        return None
    return matches[number - 1]


def place(path, target):
    """Return (new path inside the destination folder, None) or (None, the problem to say)."""
    name = folder_for(target)
    if not name:
        return None, f"The destination must be one of: {', '.join(FILE_FOLDERS)}."
    new = os.path.join(FILE_FOLDERS[name], os.path.basename(path))
    if os.path.exists(new):
        return None, f"{os.path.basename(path)} already exists in {name}."
    return new, None


def move(path, target):
    if protected(path):
        return PROTECTED
    new, problem = place(path, target)
    if problem:
        return problem
    shutil.move(path, new)
    return f"Moved {os.path.basename(path)} to {os.path.basename(os.path.dirname(new))}."


def copy(path, target):
    new, problem = place(path, target)
    if problem:
        return problem
    (shutil.copytree if os.path.isdir(path) else shutil.copy2)(path, new)
    return f"Copied {os.path.basename(path)} to {os.path.basename(os.path.dirname(new))}."


def rename(path, target):
    if protected(path):
        return PROTECTED
    new_name = target.strip() + (os.path.splitext(path)[1] if os.path.isfile(path) else "")
    new = os.path.join(os.path.dirname(path), new_name)
    if os.path.exists(new):
        return f"{new_name} already exists."
    os.rename(path, new)
    return f"Renamed to {new_name}."


def delete(path, mic, stt, silence_rms):
    """Ask for a spoken yes, then send the file to the Recycle Bin."""
    if protected(path):
        return PROTECTED
    name = os.path.basename(path)
    speak(f"Delete {name}? Say yes or no.", mic)
    words = listen(mic, stt, silence_rms)
    if not words or words[0] not in YES:
        return "Cancelled."
    send2trash(path)
    return f"Moved {name} to the Recycle Bin."


def run(cmd, mic, stt, silence_rms):
    m = OPEN.match(cmd)
    if m and cmd[5:] not in COMMANDS["apps"] and cmd[5:] not in COMMANDS["websites"]:
        kind, name = m.groups()
        matches = find(name, kind)
        if not matches and not kind:
            return None                      # not a file: let the normal "open" handling answer
        path = choose(matches, name, mic, stt, silence_rms)
        if path:
            os.startfile(path)
            speak(f"Opening {os.path.basename(path)}.", mic)
        return True

    m = DELETE.match(cmd)
    if m:
        kind, name = m.groups()
        if kind == "folder":
            speak("I only delete files.", mic)
            return True
        path = choose(find(name, "file"), f"a file called {name}", mic, stt, silence_rms)
        if path:
            speak(delete(path, mic, stt, silence_rms), mic)
        return True

    for pattern, action in ((MOVE, move), (COPY, copy), (RENAME, rename)):
        m = pattern.match(cmd)
        if m:
            kind, name, target = m.groups()
            path = choose(find(name, kind), name, mic, stt, silence_rms)
            if path:
                speak(action(path, target.strip()), mic)
            return True
    return None


def handle(cmd, mic, stt, silence_rms):
    """Run a file command. Returns None if cmd is not one, else True (already spoken)."""
    try:
        return run(cmd, mic, stt, silence_rms)
    except OSError as e:
        print("[files error]", e)
        speak("Sorry, that didn't work.", mic)
        return True