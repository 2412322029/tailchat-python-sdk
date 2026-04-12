import inspect
from typing import Callable, Optional

from .main import TailchatBaseClient, strip_mention_tag


async def textmsg_help(
    client: TailchatBaseClient, payload: dict, callback: Callable[str]
):
    if not payload.get("groupId", ""):
        result = await client.send_message(
            {
                "converseId": payload.get("converseId"),
                "content": callback(
                    f"{strip_mention_tag(payload.get('messageSnippet', ''))}"
                ),
            }
        )
    else:
        result = await client.reply_message(
            {
                "messageId": payload.get("messageId"),
                "author": payload.get("messageAuthor"),
                "content": f"{strip_mention_tag(payload.get('messageSnippet', ''))}",
            },
            {
                "groupId": payload.get("groupId"),
                "converseId": payload.get("converseId"),
                "content": callback(
                    f"{strip_mention_tag(payload.get('messageSnippet', ''))}"
                ),
            },
        )
    return result


async def echo_handler(client: TailchatBaseClient, payload: dict):
    await textmsg_help(client, payload, lambda x: f"Echo: {x}")


class CommandHelper:
    def __init__(self):
        self.commands: dict[str, Callable[[list[str]], str]] = {}
        self.command_descriptions: dict[str, str] = {}
        self._register_default_commands()

    def _register_default_commands(self):
        self.register("help", self._help, "Show available commands")
        self.register("ping", self._ping, "Ping the bot")
        self.register("echo", self._echo, "Echo the message")
        self.register("time", self._time, "Show the current time")

    def register(
        self, name: str, handler: Callable[[list[str]], str], description: str = ""
    ):
        self.commands[name] = handler
        self.command_descriptions[name] = description

    def _help(self, args: list[str]) -> str:
        if args:
            cmd = args[0]
            if cmd in self.commands:
                return f"Usage: /{cmd}"
            return f"Unknown command: {cmd}"
        command_list = "\n".join(
            [
                f"{c}: {description}"
                for c, description in self.command_descriptions.items()
            ]
        )
        return f"Available commands:\n{command_list}"

    def _ping(self, args: list[str]) -> str:
        return "pong"

    def _echo(self, args: list[str]) -> str:
        return " ".join(args) if args else "Usage: /echo <message>"

    def _time(self, args: list[str]) -> str:
        from datetime import datetime

        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    async def handle(self, inputstr: str) -> Optional[str]:
        if not inputstr.startswith("/"):
            return None

        parts = inputstr[1:].split()
        if not parts:
            return None

        cmd = parts[0]
        args = parts[1:]

        if cmd in self.commands:
            if inspect.iscoroutinefunction(self.commands[cmd]):
                return await self.commands[cmd](args)
            return self.commands[cmd](args)
        return f"Unknown command: /{cmd}"


async def command_handler(client: TailchatBaseClient, payload: dict):
    command_helper = CommandHelper()
    result = await command_helper.handle(strip_mention_tag(payload.get("messageSnippet", "")))
    if result:
        await textmsg_help(client, payload, lambda x: result)
