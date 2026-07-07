import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

TELNYX_API_KEY = os.getenv("TELNYX_API_KEY")
TELNYX_CONNECTION_ID = os.getenv("TELNYX_CONNECTION_ID")
TELNYX_PHONE_NUMBER = os.getenv("TELNYX_PHONE_NUMBER")
PUBLIC_WEBHOOK_URL = os.getenv("PUBLIC_WEBHOOK_URL")

# NEW
GROQ_MODEL = "llama-3.3-70b-versatile"

ENABLE_TTS = True

ASSESSMENT_NUMBER = os.getenv("ASSESSMENT_NUMBER", "+18054398008")