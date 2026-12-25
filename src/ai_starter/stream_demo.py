import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

def stream_chat(prompt: str):
    # 核心改动：加上 stream=True
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[{"role": "user", "content": prompt}],
        stream=True
    )

    # 像读取数据流一样遍历每一个数据块（chunk）
    for chunk in response:
        # 防御性判断：部分厂商的结束帧或心跳帧可能没有 choices
        if chunk.choices and chunk.choices[0].delta.content:
            content = chunk.choices[0].delta.content
            # end="" 取消自动换行，flush=True 强制立即刷新控制台缓冲区
            print(content, end="", flush=True)
    print()  # 最后换行

if __name__ == "__main__":
    print("AI 正在思考并实时输出：\n")
    stream_chat("简述 HTTP 长连接与 SSE（Server-Sent Events）的区别。")
