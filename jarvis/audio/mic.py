"""Microphone input: open the stream, calibrate noise, record one command."""
import numpy as np
import sounddevice as sd

from jarvis.config import CHUNK, MAX_SECS, SILENCE_SECS, SR


def open_mic():
    return sd.InputStream(samplerate=SR, channels=1, dtype="int16", blocksize=CHUNK)


def read_chunk(mic):
    return mic.read(CHUNK)[0][:, 0]


def rms(chunk):
    return float(np.sqrt(np.mean(chunk.astype(np.float32) ** 2)))


def calibrate(mic, secs=1.0):
    vals = [rms(read_chunk(mic)) for _ in range(int(secs * SR / CHUNK))]
    ambient = float(np.mean(vals))
    thresh = max(300.0, ambient * 3)
    print(f"Ambient RMS {ambient:.0f} -> speech threshold {thresh:.0f}")
    return thresh


def record_command(mic, silence_rms, wait=None):
    """Record until ~1 s of silence after speech. With `wait`, return None
    if speech doesn't start within that many seconds."""
    frames, quiet, started, idle = [], 0, False, 0
    for _ in range(int((MAX_SECS + (wait or 0)) * SR / CHUNK)):
        a = read_chunk(mic)
        if rms(a) > silence_rms:
            started, quiet = True, 0
        elif started:
            quiet += 1
        elif wait is not None:
            idle += 1
            if idle * CHUNK / SR >= wait:
                return None
            continue
        frames.append(a)
        if started and quiet * CHUNK / SR >= SILENCE_SECS:
            break
    return np.concatenate(frames).astype(np.float32) / 32768.0
