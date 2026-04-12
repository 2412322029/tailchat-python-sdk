import asyncio

from tailchat_python_sdk import bili_handler

print(asyncio.run(bili_handler.video_info(bvid="BV1thJHzgEXZ")))
