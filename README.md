# Tailchat Python SDK

Tailchat Python SDK 是一个用于 Tailchat bot消息回调服务工具包。
[https://tailchat.msgbyte.com/zh-Hans/docs/advanced-usage/openapp/bot](https://tailchat.msgbyte.com/zh-Hans/docs/advanced-usage/openapp/bot)
## 示例bot回调服务
可以自定义handler函数，处理不同类型的回调消息。

默认echo_handler函数，直接返回收到的消息。
command_handler函数，处理命令消息。
- 命令格式 ：以 / 开头的消息被视为命令
- 命令解析 ：拆分命令名和参数
- 命令执行 ：根据命令名调用对应的处理函数
- 结果返回 ：将命令执行结果作为消息返回
可以继承CommandHelper类，自定义handler函数。
```python
from tailchat_python_sdk.example_callback import run_server
from tailchat_python_sdk.handler import CommandHelper, textmsg_help

# 配置自动从环境变量获取
# TAILCHAT_API_URL
# TAILCHAT_APP_ID
# TAILCHAT_APP_SECRET

class MyCommandHelper(CommandHelper):
    def __init__(self):
        super().__init__()
        self.register("hello", self._say_hello, "say hello")
    def _say_hello(self, args):
        return f"hello, with args: {args}"

# 创建自定义命令助手实例
custom_command_helper = MyCommandHelper()

# 重写command_handler函数，使用自定义命令助手
async def custom_command_handler(client, payload):
    result = custom_command_helper.handle(payload.get("messageSnippet", ""))
    if result:
        await textmsg_help(client, payload, lambda x: result)

# 运行服务器
run_server(custom_command_handler)
```
``` 效果
you:
@bot /help

bot:
Available commands:
help: Show available commands
ping: Ping the bot
echo: Echo the message
time: Show the current time
hello: Say hello
```

## test_client 测试客户端
通过调用api直接发消息

```python
import asyncio

from tailchat_python_sdk import TailchatHTTPClient


async def main():
    client = TailchatHTTPClient()
    
    try:
        # 等待登录完成
        await client.waiting_for_login()
        print(f"Login success, user_id: {client.user_id}")
        
        # 测试 whoami 方法
        user_info = await client.whoami()
        print(f"User info: {user_info}")
        
        # 测试发送消息
        # 注意：groupId 和 converseId 应该是有效的群组 ID
        await client.send_message({
            "groupId": "69d289d605b778a981ccb576",  # 群组 ID
            "converseId": "69d289d605b778a981ccb575",  #  面板Id 
            "content": "Hello from Python SDK",
            "plain": "Hello from Python SDK"
        })
        print("Message sent successfully")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(main())

```

## 开发调试
使用ssh tunnel将本地7777端口映射到服务器7777端口，实现本地调试。
```bash
ssh -R 0.0.0.0:7777:localhost:7777 ub@your-server
```

## 贡献

欢迎提交 Issue 和 Pull Request 来帮助改进这个项目。

## 许可证

本项目采用 MIT 许可证。
