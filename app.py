from tailchat_python_sdk.bili_handler import MyCommandHelper
from tailchat_python_sdk.example_callback import run_server
from tailchat_python_sdk.handler import textmsg_help
from tailchat_python_sdk.main import strip_mention_tag

# 配置自动从环境变量获取
# TAILCHAT_API_URL
# TAILCHAT_APP_ID
# TAILCHAT_APP_SECRET

# 创建自定义命令助手实例
custom_command_helper = MyCommandHelper()

# 重写command_handler函数，使用自定义命令助手
async def custom_command_handler(client, payload):
    message = strip_mention_tag(payload.get("messageSnippet", ""))
    result = await custom_command_helper.handle(message)
    if result:
        return await textmsg_help(client, payload, lambda x: result)

if __name__ == "__main__":
    run_server(handler=custom_command_handler)