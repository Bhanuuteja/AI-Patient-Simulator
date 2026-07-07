import base64
import numpy as np
from scipy.signal import resample_poly


class AudioEncoder:
    """
    Convert Orpheus output (24 kHz float32) into
    Telnyx-compatible 8 kHz Linear16 PCM.
    """

    @staticmethod
    def encode(samples, input_rate=24000, output_rate=8000):

        # ---------- Resample ----------
        if input_rate != output_rate:

            gcd = np.gcd(input_rate, output_rate)

            up = output_rate // gcd
            down = input_rate // gcd

            samples = resample_poly(samples, up, down)

        # ---------- Normalize ----------
        samples = np.clip(samples, -1.0, 1.0)

        pcm = (samples * 32767).astype(np.int16)

        return base64.b64encode(
            pcm.tobytes()
        ).decode("utf-8")