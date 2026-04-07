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
