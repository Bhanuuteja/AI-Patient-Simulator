from pathlib import Path
from groq import Groq

from app.config import GROQ_API_KEY


class SpeechToText:

    def __init__(self):

        self.client = Groq(
            api_key=GROQ_API_KEY
        )

    def transcribe(self, audio_file: str):

        audio_path = Path(audio_file)

        if not audio_path.exists():
            raise FileNotFoundError(audio_file)

        with open(audio_path, "rb") as file:

            transcription = self.client.audio.transcriptions.create(
                file=(audio_path.name, file.read()),
                model="whisper-large-v3-turbo",
                response_format="text",
                language="en",
                temperature=0,
            )

        return transcription


if __name__ == "__main__":

    stt = SpeechToText()

    result = stt.transcribe(
        "data/audio/output.wav"
    )

    print(result)