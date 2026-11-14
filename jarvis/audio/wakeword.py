"""Wake word detection with openWakeWord."""
import openwakeword
from openwakeword.model import Model

from jarvis.config import WAKE


class WakeWord:
    def __init__(self):
        try:
            openwakeword.utils.download_models()       # first run only
        except Exception as e:
            print("Model download skipped:", e)
        self.model = Model(wakeword_models=[WAKE], inference_framework="onnx")
        self.name = list(self.model.models.keys())[0]

    def score(self, chunk):
        return self.model.predict(chunk)[self.name]

    def reset(self):
        self.model.reset()
