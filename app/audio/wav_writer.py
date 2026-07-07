import os
import wave
from datetime import datetime


class WavWriter:

    OUTPUT_DIR = "recordings"

    @classmethod
    def save(cls, audio_bytes, sample_rate):

        os.makedirs(cls.OUTPUT_DIR, exist_ok=True)

        filename = datetime.now().strftime("%Y%m%d_%H%M%S_%f") + ".wav"

        filepath = os.path.join(cls.OUTPUT_DIR, filename)

        with wave.open(filepath, "wb") as wf:

            wf.setnchannels(1)

            wf.setsampwidth(2)

            wf.setframerate(sample_rate)

            wf.writeframes(audio_bytes)

        return filepath