import requests

from app.config import (
    TELNYX_API_KEY,
    TELNYX_CONNECTION_ID,
    TELNYX_PHONE_NUMBER,
    PUBLIC_WEBHOOK_URL,
    ASSESSMENT_NUMBER,
)

BASE_URL = "https://api.telnyx.com/v2"
TEST_NUMBER = ASSESSMENT_NUMBER


class TelnyxClient:

    def __init__(self):

        self.headers = {
            "Authorization": f"Bearer {TELNYX_API_KEY}",
            "Content-Type": "application/json",
        }

    def make_call(
        self,
        to_number=TEST_NUMBER,
    ):

        if to_number != TEST_NUMBER:
            raise ValueError(
                f"Only the assessment number is allowed: {TEST_NUMBER}"
            )

        payload = {
            "connection_id": TELNYX_CONNECTION_ID,
            "to": to_number,
            "from": TELNYX_PHONE_NUMBER,

            "stream_url": f"{PUBLIC_WEBHOOK_URL.replace('https', 'wss')}/media",

            "stream_track": "both_tracks",

            "stream_bidirectional_mode": "rtp",

            "stream_bidirectional_codec": "L16",
        }

        print("\n" + "=" * 70)
        print("CREATING CALL")
        print("=" * 70)
        print(payload)

        response = requests.post(
            f"{BASE_URL}/calls",
            headers=self.headers,
            json=payload,
            timeout=30,
        )

        if response.status_code >= 400:

            print("\nTelnyx Error")
            print(response.status_code)
            print(response.text)

            response.raise_for_status()

        result = response.json()

        print("\n✓ Call Created")

        print(f"Call Control ID : {result['data']['call_control_id']}")
        print(f"Call Session ID : {result['data']['call_session_id']}")

        return result

    def get_call_ids(
        self,
        response,
    ):

        data = response["data"]

        return {
            "call_control_id": data["call_control_id"],
            "call_session_id": data["call_session_id"],
        }


if __name__ == "__main__":

    client = TelnyxClient()

    response = client.make_call()

    print("\n")

    print(client.get_call_ids(response))