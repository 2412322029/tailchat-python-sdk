import asyncio
import hashlib
import re
from os import getenv
from typing import Any, Dict, Optional

import httpx
from dotenv import load_dotenv

load_dotenv()

URL = getenv("TAILCHAT_API_URL")
APP_ID = getenv("TAILCHAT_APP_ID")
APP_SECRET = getenv("TAILCHAT_APP_SECRET")


def strip_mention_tag(text: str) -> str:
    """移除文本中的 @ 提及标签"""
    return re.sub(r"\[at=[^\]]+\][^\[]+\[/at\]", "", text).strip()


class TailchatBaseClient:
    def __init__(self, url: str = None, app_id: str = None, app_secret: str = None):
        self.url = URL or url or ""
        self.app_id = APP_ID or app_id or ""
        self.app_secret = APP_SECRET or app_secret or ""
        if not self.url or not self.app_id or not self.app_secret:
            raise ValueError(
                "Require params: apiUrl, appId, appSecret. You can set it with env"
            )
        self.jwt: Optional[str] = None
        self.user_id: Optional[str] = None
        self.login_p: Optional[asyncio.Future] = None

        # 创建 httpx 客户端
        self.client = httpx.AsyncClient(base_url=self.url)

    def start_login(self):
        if self.login_p is None:
            self.login_p = asyncio.ensure_future(self.login())

    async def login(self):
        try:
            print("Login...")
            response = await self.client.post(
                "/api/openapi/bot/login",
                json={
                    "appId": self.app_id,
                    "token": self.get_bot_token(),
                },
            )
            response.raise_for_status()
            data = response.json()

            # NOTICE: 注意，有30天过期时间，需要定期重新登录以换取新的token
            # 这里先不换
            self.jwt = data.get("data", {}).get("jwt")
            self.user_id = data.get("data", {}).get("userId")
            if self.jwt and self.user_id:
                print("tailchat openapp login success!")
            else:
                raise ValueError(f"Login failed, response: {data}")
        except Exception as err:
            print(f"Error: {err}")
            raise ValueError(
                f"Login failed, please check application credentials or network(Error: {str(err)})"
            )

    async def waiting_for_login(self):
        if self.login_p is None:
            self.start_login()
        await self.login_p

    async def call(self, action: str, params: Dict[str, Any] = None):
        try:
            await self.waiting_for_login()
            print(f"Calling: {action}; Params: {params}")
            headers = {}
            if self.jwt:
                headers["X-Token"] = self.jwt
                print(f"Using token: {self.jwt[:10]}...")

            response = await self.client.post(
                "/api/" + action.replace(".", "/"), json=params or {}, headers=headers
            )
            response.raise_for_status()
            data = response.json()
            # print(f"Response: {data}")
            return data.get("data")
        except httpx.HTTPError as err:
            print(f"Service Call Failed: {err}")
            if err.response:
                data = err.response.text
                raise ValueError(data)

    async def whoami(self):
        return await self.call("user.whoami")

    def get_bot_token(self):
        return hashlib.md5((self.app_id + self.app_secret).encode()).hexdigest()

    async def send_message(self, payload: Dict[str, Any]):
        return await self.call("chat.message.sendMessage", payload)

    async def reply_message(self, reply_info: Dict[str, Any], payload: Dict[str, Any]):
        return await self.send_message(
            {
                **payload,
                "meta": {
                    **payload.get("meta", {}),
                    "mentions": [reply_info.get("author", "")],
                    "reply": {
                        "_id": reply_info.get("messageId", ""),
                        "author": reply_info.get("author", ""),
                        "content": reply_info.get("content", ""),
                    },
                },
                "content": f"[at={reply_info.get('author', '')}][/at] {payload.get('content', '')}",
            }
        )

    async def close(self):
        await self.client.aclose()


class TailchatHTTPClient(TailchatBaseClient):
    """Tailchat HTTP 客户端"""

    pass

if __name__ == "__main__":
    print(strip_mention_tag("[at=69d395d962b5addfe7ef341f]bot[/at] 啊是的3"))
