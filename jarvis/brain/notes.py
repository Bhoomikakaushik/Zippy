"""Voice notes: "take a note buy milk" appends a timestamped line to NOTES_FILE."""
import datetime
import re

from jarvis.config import NOTES_FILE

NOTE = re.compile(
    r"^\W*(?:(?:take|make|add|write|save) (?:a )?note|note down|remember that)\b[\s,:]*(?:(?:that|to)\b[\s,:]*)?(.+)$",
    re.IGNORECASE,
)


def handle(text):
    """Save a note if text is one. Returns the sentence to say, or None if text is not a note."""
    match = NOTE.match(text)
    if not match:
        return None
    try:
        with open(NOTES_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M}] {match.group(1).strip()}\n")
    except OSError as e:
        print("[notes error]", e)
        return "Sorry, I couldn't save the note."
    return "Note saved."