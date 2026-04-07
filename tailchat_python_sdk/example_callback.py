import os
from typing import Callable, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from handler import echo_handler
from main import TailchatBaseClient

load_dotenv()

app = FastAPI()

host = os.getenv("TAILCHAT_API_URL")
app_id = os.getenv("TAILCHAT_APP_ID")
app_secret = os.getenv("TAILCHAT_APP_SECRET")

client: Optional[TailchatBaseClient] = None
message_handler: Optional[Callable[[TailchatBaseClient, dict], None]] = None


def set_message_handler(handler: Callable[[TailchatBaseClient, dict], None]=echo_handler):
    global message_handler
    message_handler = handler



@app.post("/bot/callback")
async def bot_callback(request: Request):
    try:
        data = await request.json()
        if data is None:
            return {"error": "Invalid JSON data"}, 400

        type_ = data.get("type")

        if type_ == "message":
            payload = data.get("payload")
            if payload:
                handler = message_handler or echo_handler
                try:
                    result = await handler(client, payload)
                    print("send message success:", result)
                except Exception as err:
                    print("send message failed:", err)
    except Exception as err:
        print("Error processing request:", err)
        return {"error": "Internal server error"}, 500

    return "Bot Callback Page"


def run_server(handler: Callable = None, host: str = "0.0.0.0", port: int = 7777):
    import uvicorn
    from handler import command_handler
    
    global client
    client = TailchatBaseClient(host, app_id, app_secret)
    set_message_handler(command_handler)

    uvicorn.run(app, host=host, port=port)


if __name__ == "__main__":
    run_server()
