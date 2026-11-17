"""Screenshot of the whole desktop with mss (pure Python; handles several monitors and display scaling)."""
import datetime
import os

import mss
import mss.tools

from jarvis.config import SCREENSHOT_DIR


def take():
    """Save a screenshot into SCREENSHOT_DIR. Returns the sentence to say."""
    try:
        os.makedirs(SCREENSHOT_DIR, exist_ok=True)
        path = os.path.join(SCREENSHOT_DIR, datetime.datetime.now().strftime("screenshot_%Y-%m-%d_%H-%M-%S.png"))
        with mss.mss() as screen:
            shot = screen.grab(screen.monitors[0])          # monitors[0] = all screens together
        mss.tools.to_png(shot.rgb, shot.size, output=path)
    except Exception as e:
        print("[screenshot error]", e)
        return "Sorry, I couldn't take the screenshot."
    print("Saved:", path)
    return "Screenshot saved."
