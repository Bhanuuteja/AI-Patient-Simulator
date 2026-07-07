from fastapi import FastAPI, WebSocket

app = FastAPI()


@app.websocket("/media")
async def media_socket(websocket: WebSocket):

    await websocket.accept()

    print("=" * 70)
    print("TELNYX MEDIA STREAM CONNECTED")
    print("=" * 70)

    try:

        while True:

            message = await websocket.receive_text()

            print(message[:200])

    except Exception as e:

        print(e)

        print("Media Stream Closed")