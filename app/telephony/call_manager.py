from app.audio.encoder import AudioEncoder
from app.pipeline.voice_agent import VoiceAgent


class CallManager:

    def __init__(self):

        self.agent = VoiceAgent()

    def process_audio(self, wav_path, call_id=None):

        """
        Complete AI pipeline.

        WAV
            ↓
        Whisper
            ↓
        Conversation
            ↓
        TTS (optional)

        Returns:
            dict or None
        """

        result = self.agent.process(
            wav_path,
            call_id=call_id,
        )

        if result is None:
            return None

        return result

    def encode_response(self, result):

        """
        Convert TTS output into
        Telnyx-compatible payload.

        In development mode (ENABLE_TTS=False),
        no audio is generated.
        """

        # ------------------------------------------
        # Development mode (no TTS)
        # ------------------------------------------

        if result["samples"] is None:

            result["payload"] = None

            return result

        # ------------------------------------------
        # Production mode
        # ------------------------------------------

        payload = AudioEncoder.encode(
            result["samples"],
            input_rate=result["sample_rate"],
            output_rate=8000,
        )

        result["payload"] = payload

        return result