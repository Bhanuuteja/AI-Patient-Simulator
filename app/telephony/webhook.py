import asyncio
import json
from dataclasses import dataclass
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect

from app.audio.buffer import AudioBuffer
from app.audio.decoder import AudioDecoder
from app.audio.wav_writer import WavWriter
from app.telephony.call_manager import CallManager
from app.recorder.media_recorder import MediaRecorder
from fastapi import FastAPI
from app.api import router as api_router
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)
app.mount("/dashboard", StaticFiles(directory="frontend", html=True), name="frontend")

@dataclass
class UtteranceJob:
    pcm: bytes
    sample_rate: int


@app.get("/")
async def root():
    return {
        "status": "running",
        "message": "Patient Voice Bot API"
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy"
    }


# ==========================================================
# TELNYX EVENTS
# ==========================================================

@app.post("/webhook")
async def webhook(request: Request):
    try:
        payload = await request.json()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid JSON payload: {e}")

    event = payload.get("data", {}).get("event_type")

    if not event:
        raise HTTPException(status_code=400, detail="Missing data.event_type")

    print("\n" + "=" * 80)
    print(f"TELNYX EVENT : {event}")
    print("=" * 80)

    return {"status": "ok"}


# ==========================================================
# MEDIA STREAM
# ==========================================================

@app.websocket("/media")
async def media_socket(ws: WebSocket):

    await ws.accept()

    # Per-websocket state to avoid cross-call leakage.
    buffer = AudioBuffer(
        sample_rate=8000,
        sample_width=2,
        silence_seconds=1.2,
        min_utterance_seconds=0.5,
        max_utterance_seconds=20,
        speech_threshold=500,
    )
    call_manager = CallManager()
    recorder = MediaRecorder()
    processing = False
    call_session_id = None
    call_closed = False
    utterance_queue: asyncio.Queue[Optional[UtteranceJob]] = asyncio.Queue()
    send_lock = asyncio.Lock()

    async def handle_utterance(job: UtteranceJob):

        filename = WavWriter.save(
            job.pcm,
            sample_rate=job.sample_rate,
        )

        print(f"Recording : {filename}")

        result = await asyncio.to_thread(
            call_manager.process_audio,
            filename,
            call_id=call_session_id,
        )

        if result is None:
            print("No AI response generated.")
            return

        result = call_manager.encode_response(result)

        print("\nPatient:")
        print(result["patient_reply"])

        # --------------------------------------
        # Development mode (no TTS)
        # --------------------------------------

        if result["samples"] is None:
            print("\nTTS disabled - transcript only.")
            return

        # --------------------------------------
        # Record patient audio
        # --------------------------------------

        recorder.add_patient_audio(
            result["samples"],
            result["sample_rate"],
        )

        print("\nSending response...")

        async with send_lock:
            await ws.send_json(
                {
                    "event": "media",
                    "media": {
                        "payload": result["payload"]
                    }
                }
            )

        print("✓ Response sent")
        print("Waiting for receptionist...")

    async def utterance_worker():

        while True:

            job = await utterance_queue.get()

            try:
                if job is None:
                    return

                await handle_utterance(job)

            except Exception as e:
                print("\nPipeline Error")
                print(e)
                import traceback
                traceback.print_exc()

            finally:
                utterance_queue.task_done()

    worker_task = asyncio.create_task(utterance_worker())

    print("\n" + "=" * 80)
    print("MEDIA WEBSOCKET CONNECTED")
    print("=" * 80)

    sample_rate = 8000

    try:

        while True:

            raw = await ws.receive_text()

            try:
                message = json.loads(raw)
            except json.JSONDecodeError:
                print("Invalid media message: expected JSON")
                continue

            event = message.get("event")

            # -------------------------------------------------

            if event == "connected":

                print("✓ Connected")

            # -------------------------------------------------

            elif event == "start":

                start = message["start"]

                media = start["media_format"]

                sample_rate = media["sample_rate"]

                print("\n" + "=" * 70)
                print("STREAM STARTED")
                print("=" * 70)

                print(f"Call Session : {start['call_session_id']}")
                print(f"Call Control : {start['call_control_id']}")

                print()

                print(f"Encoding    : {media['encoding']}")
                print(f"Sample Rate : {media['sample_rate']}")
                print(f"Channels    : {media['channels']}")

                call_session_id = start.get("call_session_id")

                recorder.start_call(call_id=call_session_id)

            # -------------------------------------------------

            elif event == "media":

                payload = message["media"]["payload"]

                if not payload:
                    continue

                audio_bytes = AudioDecoder.decode(payload)

                recorder.add_receptionist_audio(audio_bytes)

                pcm = buffer.add(audio_bytes)

                if buffer.byte_count > 0:
                    print(f"Buffered {buffer.byte_count} bytes")

                if not pcm:
                    continue

                await utterance_queue.put(
                    UtteranceJob(pcm=pcm, sample_rate=sample_rate)
                )

                print("Queued utterance for processing")

            # -------------------------------------------------

            elif event == "stop":

                print("\nStreaming Finished")

                pcm = buffer.flush()

                if pcm:
                    await utterance_queue.put(
                        UtteranceJob(pcm=pcm, sample_rate=sample_rate)
                    )

                await utterance_queue.join()

                await utterance_queue.put(None)

                await worker_task

                recorder.stop_call()

                recorder.reset()

                call_closed = True

                break

            # -------------------------------------------------

            elif event == "error":

                print(json.dumps(message, indent=4))

            # -------------------------------------------------

            else:

                print(message)

    except WebSocketDisconnect:

        print("\nWebSocket Closed")

        if not call_closed:
            await utterance_queue.put(None)
            await worker_task
            recorder.stop_call()
            recorder.reset()

    except Exception as e:
        print(e)
        import traceback
        traceback.print_exc()

        if not call_closed:
            await utterance_queue.put(None)
            await worker_task
            recorder.stop_call()
            recorder.reset()