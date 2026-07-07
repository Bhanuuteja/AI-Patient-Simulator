import json
import random
from io import BytesIO
from pathlib import Path

import soundfile as sf
from groq import Groq

from app.config import GROQ_API_KEY


class TextToSpeech:

    MALE_VOICES = [
        "troy",
        "daniel",
        "austin",
    ]

    FEMALE_VOICES = [
        "hannah",
        "diana",
    ]

    def __init__(self):

        self.client = Groq(api_key=GROQ_API_KEY)

        self.model = "canopylabs/orpheus-v1-english"

    def synthesize(
        self,
        text: str,
        voice: str = None,
        speed: float = 1.0,  # kept for compatibility
    ):
        """
        Generate speech using Groq Orpheus.

        Returns:
            samples (numpy.ndarray)
            sample_rate (int)
        """

        selected_voice = voice or "troy"

        response = self.client.audio.speech.create(
            model=self.model,
            voice=selected_voice,
            input=text,
            response_format="wav",
        )

        audio_bytes = response.read()

        samples, sample_rate = sf.read(
            BytesIO(audio_bytes),
            dtype="float32",
        )

        return samples, sample_rate

    def save_audio(
        self,
        text: str,
        output_file: str = "data/audio/output.wav",
        voice: str = None,
        speed: float = 1.0,
    ):

        samples, sample_rate = self.synthesize(
            text=text,
            voice=voice,
            speed=speed,
        )

        output_path = Path(output_file)
        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        sf.write(
            str(output_path),
            samples,
            sample_rate,
        )

        return str(output_path)


if __name__ == "__main__":

    tts = TextToSpeech()

    samples, sample_rate = tts.synthesize(
        "[worried] Hi... I'm calling because I'm concerned about my recent blood test results."
    )

    print(f"\nSample Rate : {sample_rate}")
    print(f"Samples     : {len(samples)}")

    path = tts.save_audio(
        "[worried] Hi... I'm calling because I'm concerned about my recent blood test results."
    )

    print(f"\nAudio saved to {path}")