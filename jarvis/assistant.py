"""assistant.py Main loop: announce due timers, wait for the wake word, run the conversation."""
import time

from jarvis.audio.mic import calibrate, open_mic, read_chunk, record_command, rms
from jarvis.audio.stt import SpeechToText
from jarvis.audio.tts import speak
from jarvis.audio.wakeword import WakeWord
from jarvis.brain import llm, router, timers
from jarvis.config import DEBUG, FOLLOWUP_SECS, THRESH
from jarvis.ui import server as ui


def converse(mic, stt, silence_rms):
    """Answer commands until goodbye, an empty follow-up, or FOLLOWUP_SECS of silence.
    Returns False if the user asked to quit."""
    ui.send("state", v="listening")
    audio, follow_up, running = record_command(mic, silence_rms), False, True
    while audio is not None and running:
        text = stt.transcribe(audio)
        print("Heard:", text)
        if not text and follow_up:
            break
        ui.send("heard", text=text)
        running = router.handle(text, mic, stt, silence_rms)
        if running:
            ui.send("state", v="listening")
        audio = record_command(mic, silence_rms, FOLLOWUP_SECS) if running else None
        follow_up = True
    if running:
        print("(no follow-up, say 'Hey Zippy' again)")
    ui.send("state", v="idle")
    return running


def run():
    print("Starting...")
    ui.start()
    wake, stt = WakeWord(), SpeechToText()
    llm.warm_up()
    with open_mic() as mic:
        silence_rms = calibrate(mic)
        ui.send("state", v="idle")
        print("Say 'Hey Zippy', then your command. Ctrl+C to stop.")
        running, n, peak = True, 0, 0.0
        while running:
            for message in timers.pop_due():
                speak(message, mic)
                wake.reset()
            chunk = read_chunk(mic)
            score = wake.score(chunk)
            if DEBUG:
                peak, n = max(peak, score), n + 1
                if n % 25 == 0:
                    print(f"[debug] mic RMS {rms(chunk):.0f} | peak wake score {peak:.2f}")
                    peak = 0.0
            if score > THRESH:
                print("(wake word detected, listening...)")
                wake.reset()
                speak("Hiii!", mic)          # NEW: greet when the wake word is heard
                wake.reset()   
                running = converse(mic, stt, silence_rms)
                wake.reset()
                time.sleep(0.5)