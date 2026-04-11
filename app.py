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