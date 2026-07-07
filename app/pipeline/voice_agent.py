from app.config import ENABLE_TTS
from app.pipeline.conversation import Conversation
from app.speech.stt import SpeechToText
from app.speech.tts import TextToSpeech


class VoiceAgent:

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

        self.stt = SpeechToText()

        self.chat = Conversation()

        self.tts = TextToSpeech()

        import random
        gender = (
            self.chat.scenario["patient"]
            .get("gender", "male")
            .strip()
            .lower()
        )

        if gender == "female":
            self.voice = random.choice(self.FEMALE_VOICES)
        else:
            self.voice = random.choice(self.MALE_VOICES)

        print(f"\n🎤 Selected Voice : {self.voice}")

        # Stores incomplete receptionist speech
        self.partial_transcript = ""

    def process(self, wav_path: str, call_id: str | None = None):

        print("\n" + "=" * 70)
        print("VOICE AGENT")
        print("=" * 70)

        # --------------------------------------------------
        # Speech -> Text
        # --------------------------------------------------

        print("\nTranscribing audio...")

        transcript = self.stt.transcribe(wav_path).strip()

        if not transcript:

            print("Empty transcript.")

            return None

        # --------------------------------------------------
        # Merge with previous partial sentence
        # --------------------------------------------------

        if self.partial_transcript:

            transcript = (
                self.partial_transcript +
                " " +
                transcript
            ).strip()

        lower = transcript.lower()

        incomplete = (

            lower.endswith((
                "and",
                "or",
                "but",
                "because",
                "if",
                "so",
                "then",
            ))

            or transcript.endswith("...")

            or len(transcript.split()) < 4
        )

        if incomplete:

            print("\nWaiting for complete receptionist sentence...")

            self.partial_transcript = transcript

            return None

        self.partial_transcript = ""

        print("\n========== RECEPTIONIST ==========")
        print(transcript)

        # --------------------------------------------------
        # LLM Conversation
        # --------------------------------------------------

        print("\nGenerating patient response...")

        patient_reply = self.chat.reply(transcript)

        print("\n========== PATIENT ==========")
        print(patient_reply)

        # --------------------------------------------------
        # Save Conversation
        # --------------------------------------------------

        transcript_file = self.chat.save_transcript(
            call_id=call_id
        )

        print(f"\nTranscript saved to:\n{transcript_file}")

        # --------------------------------------------------
        # Development Mode
        # --------------------------------------------------

        if not ENABLE_TTS:

            print("\n========== TTS DISABLED ==========")

            return {
                "transcript": transcript,
                "patient_reply": patient_reply,
                "samples": None,
                "sample_rate": None,
                "transcript_file": transcript_file,
            }

        # --------------------------------------------------
        # Text -> Speech
        # --------------------------------------------------

        print("\nSynthesizing speech...")

        samples, sample_rate = self.tts.synthesize(
            patient_reply,
            voice=self.voice
        )

        print("\n========== TTS ==========")
        print(f"Sample Rate : {sample_rate}")
        print(f"Samples     : {len(samples)}")

        return {
            "transcript": transcript,
            "patient_reply": patient_reply,
            "samples": samples,
            "sample_rate": sample_rate,
            "transcript_file": transcript_file,
        }

    def save_transcript(self):

        return self.chat.save_transcript()