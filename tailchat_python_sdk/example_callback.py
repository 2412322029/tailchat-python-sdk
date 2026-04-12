import inspect
import os
from typing import Callable, Coroutine, Optional

import httpx
import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.responses import StreamingResponse

from .handler import echo_handler, textmsg_help
from .main import TailchatBaseClient

load_dotenv()

app = FastAPI()

host = os.getenv("TAILCHAT_API_URL")
app_id = os.getenv("TAILCHAT_APP_ID")
app_secret = os.getenv("TAILCHAT_APP_SECRET")

client: Optional[TailchatBaseClient] = None
message_handler: Optional[Callable[[TailchatBaseClient, dict], Coroutine[None, None, None]]] = None


def set_message_handler(
    handler: Callable[[TailchatBaseClient, dict], Coroutine[None, None, None]] = echo_handler,
):
    global message_handler
    message_handler = handler


@app.post("/bot/callback")
async def bot_callback(request: Request):
    try:
        data = await request.json()
        if data is None:
            raise HTTPException(status_code=400, detail="无效的JSON数据")

        type_ = data.get("type")

        if type_ == "message":
            payload = data.get("payload")
            if payload:
                handler = message_handler or echo_handler
                try:
                    if inspect.iscoroutinefunction(handler):
                        result = await handler(client, payload)
                    else:
                        result = handler(client, payload)
                    print("send message success:", result)
                except Exception as err:
                    raise err
    except Exception as e:
        print("Error processing request:", e)
        await textmsg_help(client, payload, lambda x, err=e: f"错误: {str(err)}")
        raise HTTPException(status_code=500, detail="服务器错误")



    return "Bot Callback Page"

@app.get("/bot/callback")
async def proxy_url(url: str = Query(None)):
    if not url:
        raise HTTPException(status_code=400, detail="url参数不能为空")
    if url.startswith("//"):
        url = "https:" + url
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, follow_redirects=True)
            response.raise_for_status()

            # 获取内容类型
            content_type = response.headers.get(
                "content-type", "application/octet-stream"
            )

            # 返回流式响应
            return StreamingResponse(
                content=response.aiter_bytes(),
                media_type=content_type,
                headers={
                    "Cache-Control": "public, max-age=3600",
                    "Access-Control-Allow-Origin": "*",
                },
            )
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"代理请求失败: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"服务器错误: {str(e)}")


def run_server(handler: Callable[[TailchatBaseClient, dict], Coroutine[None, None, None]] = None, host: str = "0.0.0.0", port: int = 7777):
    global client
    client = TailchatBaseClient(host, app_id, app_secret)
    set_message_handler(handler)

    uvicorn.run(app, host=host, port=port)
