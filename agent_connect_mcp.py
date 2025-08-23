import asyncio
import os
os.environ["OPENAI_AGENTS_DISABLE_TRACING"] = "1"
import shutil
import subprocess
import time
from typing import Any
from openai import AsyncOpenAI
from agents import set_default_openai_client
from dotenv import load_dotenv
load_dotenv()

custom_client = AsyncOpenAI(
    base_url="https://netmind.viettel.vn/dgx-qwq/v1",  
    api_key=os.getenv("QWEN_API_KEY") 
)
set_default_openai_client(custom_client)

from agents import set_default_openai_api
set_default_openai_api("chat_completions")

from agents import Agent, Runner
from agents.mcp import MCPServer, MCPServerSse
from agents.model_settings import ModelSettings

model = "Qwen/Qwen3-30B-A3B-Instruct-2507-FP8-server-78"  

async def run(mcp_server: MCPServer):
    agent = Agent(
        name="Qwen Assistant",
        model=model,
        instructions="Bạn là một trợ lý AI thông minh. Sử dụng các công cụ có sẵn để trả lời câu hỏi của người dùng một cách chính xác và hữu ích.",
        mcp_servers=[mcp_server],
        model_settings=ModelSettings(tool_choice="auto"),
    )
    
    message = "Thời tiết ở Hà Nội hôm nay như thế nào?"
    print(f"\n\nĐang chạy: {message}")
    
    result = await Runner.run(
        starting_agent=agent, 
        input=[{"role": "user", "content": message}], 
        max_turns=10
    )
    
    print("Kết quả:", result)
    print("Raw responses:", result.raw_responses)
    
    # Thêm một câu hỏi tiếp theo
    new_input = result.to_input_list() + [{"role": "user", "content": "Cảm ơn bạn!"}]
    result = await Runner.run(agent, new_input)
    print("Kết quả cuối cùng:", result.final_output)

async def main():
    async with MCPServerSse(
        name="SSE Python Server",
        params={
            "url": "http://localhost:8000/sse",  # Đảm bảo MCP server đang chạy
        },
    ) as server:
        await run(server)

if __name__ == "__main__":
    if not shutil.which("uv"):
        raise RuntimeError(
            "uv chưa được cài đặt. Vui lòng cài đặt: https://docs.astral.sh/uv/getting-started/installation/"
        )
    
    asyncio.run(main())