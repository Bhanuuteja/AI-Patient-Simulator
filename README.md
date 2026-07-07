Voice Bot Patient Simulator

This project runs an automated patient caller that tests the Athena assessment line at +18054398008.
It places calls, streams patient audio, captures call artifacts, evaluates outcomes, and produces bug reports.

Setup

1. Create and activate a virtual environment.
2. Install dependencies:

python -m pip install -r requirements.txt

3. Copy .env.example to .env and fill values.

Run

1. Start the FastAPI server:

uvicorn app.telephony.webhook:app --host 0.0.0.0 --port 8000 --reload

2. Expose local server (example with ngrok):

ngrok http 8000

3. Set PUBLIC_WEBHOOK_URL in .env to your public HTTPS URL.

4. Place a test call to the assessment number:

python -m app.telephony.telnyx_client

5. Optional end-to-end assessment flow:

python -m app.assessment

Output Artifacts

- Full call audio is saved per call in data/calls/<timestamp>_<call_session_id>/conversation.wav
- OGG export is attempted at data/calls/<timestamp>_<call_session_id>/conversation.ogg
- Per-call transcripts are saved in data/transcripts/call_<call_session_id>.txt
- Latest rolling transcript is data/transcripts/latest.txt
- Evaluations are saved to data/reports/evaluation_<timestamp>.json and data/reports/latest.json
- Markdown reports are saved to data/reports/report_<timestamp>.md

Challenge Notes

- Calls are restricted in code to the assessment number +18054398008.
- Use one consistent originating phone number for all assessment calls.
- Collect at least 10 complete calls before submission.

Recommended Submission Folder Contents

- Source code
- .env.example (no secrets)
- README
- ARCHITECTURE.md
- BUG_REPORT.md
- At least 10 call folders under data/calls with audio and transcripts
