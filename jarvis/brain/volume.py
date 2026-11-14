"""System volume control on Windows, by pressing the keyboard volume keys."""
import ctypes

from jarvis.config import VOLUME_STEP

VK_MUTE, VK_DOWN, VK_UP = 0xAD, 0xAE, 0xAF
KEYEVENTF_KEYUP = 0x0002
muted = False                      # Windows has no mute query here; assumes unmuted at start


def press(vk, times=1):
    for _ in range(times):
        ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
        ctypes.windll.user32.keybd_event(vk, 0, KEYEVENTF_KEYUP, 0)


def change(action):
    """Apply "up", "down", "mute" or "unmute". Returns the sentence to say."""
    global muted
    if action in ("up", "down"):
        press(VK_UP if action == "up" else VK_DOWN, VOLUME_STEP // 2)
        muted = False
        return f"Volume {action}."
    if (action == "mute") == muted:
        return "Already muted." if muted else "Already unmuted."
    press(VK_MUTE)
    muted = not muted
    return "Muted." if muted else "Unmuted."