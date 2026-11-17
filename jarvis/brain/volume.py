import re

from jarvis.config import VOLUME_STEP


def endpoint():
    """Volume control of the default speakers. pycaw is imported here so a missing or blocked
    pycaw only breaks the volume commands, not the whole assistant."""
    from pycaw.pycaw import AudioUtilities
    return AudioUtilities.GetSpeakers().EndpointVolume


def change(action, level=None):
    """Apply "get", "up", "down", "set" (needs level), "mute" or "unmute". Returns the sentence to say."""
    try:
        volume = endpoint()
        current = round(volume.GetMasterVolumeLevelScalar() * 100)
        if action == "get":
            return f"Volume is {current} percent" + (", muted." if volume.GetMute() else ".")
        if action in ("up", "down", "set"):
            if action != "set":
                level = current + (VOLUME_STEP if action == "up" else -VOLUME_STEP)
            level = max(0, min(100, level))
            volume.SetMasterVolumeLevelScalar(level / 100, None)
            volume.SetMute(0, None)                  # like the keyboard keys, changing the volume unmutes
            return f"Volume {level} percent."
        mute = action == "mute"
        if bool(volume.GetMute()) == mute:
            return "Already muted." if mute else "Already unmuted."
        volume.SetMute(mute, None)
        return "Muted." if mute else "Unmuted."
    except Exception as e:
        print("[volume error]", e)
        return "Sorry, I couldn't change the volume."


def set_level(cmd):
    """Set an exact level from a command like "volume to 60" or "set volume 60 percent".
    Returns the sentence to say, or None if cmd has no volume level."""
    match = re.search(r"\bvolume\b(?!.*\bby\b)\D*(\d{1,3})", cmd)
    return change("set", min(100, int(match.group(1)))) if match else None

