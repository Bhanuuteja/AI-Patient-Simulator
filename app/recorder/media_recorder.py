from pathlib import Path
from datetime import datetime
import wave
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly


class MediaRecorder:
    """
    Records the complete phone conversation.

    Receptionist audio:
        8 kHz PCM bytes from Telnyx

    Patient audio:
        24 kHz float32 from Kokoro

    Everything is converted to 8 kHz 16-bit PCM and
    written into a single conversation.wav.
    """

    def __init__(self):

        self.frames = []

        self.call_dir = None

        self.output_file = None

        self.ogg_output_file = None

    # ---------------------------------------------------------

    def start_call(self, call_id: str | None = None):

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        call_folder = timestamp

        if call_id:
            safe_call_id = "".join(
                c if c.isalnum() or c in "_-" else "_"
                for c in call_id
            )
            call_folder = f"{timestamp}_{safe_call_id}"

        self.call_dir = Path("data/calls") / call_folder

        self.call_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

        self.output_file = self.call_dir / "conversation.wav"
        self.ogg_output_file = self.call_dir / "conversation.ogg"

        self.frames = []

        print(f"\nRecording Call -> {self.output_file}")

    # ---------------------------------------------------------

    def add_receptionist_audio(self, pcm_bytes: bytes):

        """
        Telnyx already sends:
            L16
            8000 Hz
            mono
        """

        self.frames.append(pcm_bytes)

    # ---------------------------------------------------------

    def add_patient_audio(
        self,
        samples,
        sample_rate,
    ):

        """
        Kokoro returns:

            float32
            24000 Hz
        """

        if sample_rate != 8000:

            gcd = np.gcd(sample_rate, 8000)

            up = 8000 // gcd

            down = sample_rate // gcd

            samples = resample_poly(
                samples,
                up,
                down,
            )

        samples = np.clip(
            samples,
            -1.0,
            1.0,
        )

        pcm = (
            samples * 32767
        ).astype(np.int16)

        self.frames.append(
            pcm.tobytes()
        )

    # ---------------------------------------------------------

    def stop_call(self):

        if not self.frames:

            print("No audio recorded.")

            return None

        with wave.open(
            str(self.output_file),
            "wb",
        ) as wf:

            wf.setnchannels(1)

            wf.setsampwidth(2)

            wf.setframerate(8000)

            for frame in self.frames:

                wf.writeframes(frame)

        try:
            samples, sr = sf.read(str(self.output_file), dtype="int16")
            sf.write(str(self.ogg_output_file), samples, sr, format="OGG")
            print(f"OGG Export Saved -> {self.ogg_output_file}")
        except Exception as e:
            print(f"OGG export skipped: {e}")

        print(f"\nConversation Saved -> {self.output_file}")

        return self.output_file

    # ---------------------------------------------------------

    def reset(self):

        self.frames = []

        self.call_dir = None

        self.output_file = None

        self.ogg_output_file = None

# Global recorder instance
recorder = MediaRecorder()