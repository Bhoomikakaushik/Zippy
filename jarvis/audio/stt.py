"""Speech to text with faster-whisper."""
import os
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"    # must be set before faster_whisper loads

from faster_whisper import WhisperModel

from jarvis.config import LANGUAGE, WHISPER_SIZE


class SpeechToText:
    def __init__(self):
        # CPU keeps the GPU free for the LLM
        self.model = WhisperModel(WHISPER_SIZE, device="cpu", compute_type="int8")

    def transcribe(self, audio):
        segs, _ = self.model.transcribe(audio, language=LANGUAGE, vad_filter=True, beam_size=1)
        return " ".join(s.text for s in segs).strip()
