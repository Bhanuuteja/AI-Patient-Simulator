from collections import deque
import numpy as np


class AudioBuffer:

    def __init__(
        self,
        sample_rate=8000,
        sample_width=2,
        silence_seconds=1.2,
        min_utterance_seconds=0.7,
        max_utterance_seconds=30,
        speech_threshold=500,
    ):

        self.sample_rate = sample_rate

        self.sample_width = sample_width

        self.speech_threshold = speech_threshold

        self.buffer = deque()

        self.byte_count = 0

        self.speech_started = False

        self.trailing_silence_bytes = 0

        self.silence_bytes = int(
            silence_seconds *
            sample_rate *
            sample_width
        )

        self.min_utterance_bytes = int(
            min_utterance_seconds *
            sample_rate *
            sample_width
        )

        self.max_utterance_bytes = int(
            max_utterance_seconds *
            sample_rate *
            sample_width
        )

        # Smooth speech detection over the last few packets
        self.energy_history = deque(maxlen=5)

            # ---------------------------------------------------------
    # Speech Detection
    # ---------------------------------------------------------

    def _is_speech(self, audio_bytes):

        if not audio_bytes:
            return False

        samples = np.frombuffer(
            audio_bytes,
            dtype=np.int16,
        )

        if samples.size == 0:
            return False

        energy = float(np.mean(np.abs(samples)))

        self.energy_history.append(energy)

        avg_energy = sum(self.energy_history) / len(self.energy_history)

        return avg_energy >= self.speech_threshold

    # ---------------------------------------------------------
    # Add Audio
    # ---------------------------------------------------------

    def add(self, audio_bytes):

        if not audio_bytes:
            return None

        speech = self._is_speech(audio_bytes)

        # --------------------------------------------------
        # Ignore leading silence
        # --------------------------------------------------

        if not self.speech_started:

            if not speech:
                return None

            self.speech_started = True

        # --------------------------------------------------
        # Store every packet after speech begins
        # --------------------------------------------------

        self.buffer.append(audio_bytes)

        self.byte_count += len(audio_bytes)

        # --------------------------------------------------
        # Speaking
        # --------------------------------------------------

        if speech:

            self.trailing_silence_bytes = 0

        # --------------------------------------------------
        # Silence
        # --------------------------------------------------

        else:

            self.trailing_silence_bytes += len(audio_bytes)

            if (
                self.trailing_silence_bytes >= self.silence_bytes
                and self.byte_count >= self.min_utterance_bytes
            ):

                return self.flush()

        # --------------------------------------------------
        # Safety limit
        # --------------------------------------------------

        if self.byte_count >= self.max_utterance_bytes:

            print("Maximum utterance length reached.")

            return self.flush()

        return None
        # ---------------------------------------------------------
    # Flush
    # ---------------------------------------------------------

    def flush(self):

        if not self.buffer:

            return None

        audio = b"".join(self.buffer)

        self.reset()

        return audio

    # ---------------------------------------------------------
    # Reset
    # ---------------------------------------------------------

    def reset(self):

        self.buffer.clear()

        self.byte_count = 0

        self.trailing_silence_bytes = 0

        self.speech_started = False

        self.energy_history.clear()