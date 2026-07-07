import base64


class AudioDecoder:

    @staticmethod
    def decode(payload):

        return base64.b64decode(payload)