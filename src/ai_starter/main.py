import os
from dotenv import load_dotenv
from openai import OpenAI

# 1. 加载 .env 文件中的环境变量
load_dotenv()

# 2. 初始化客户端（就像初始化一个 HTTP Client）
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

def ask_ai(prompt: str) -> str:
    """向大模型发送请求并获取回复"""
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[
            # System Prompt：给 AI 设定人设和输出规范
            {"role": "system", "content": "你是一位资深的后端架构师，回答问题简洁、专业、直击要点。"},
            # User Prompt：用户的具体输入
            {"role": "user", "content": prompt}
        ],
        temperature=0.7  # 控制创造力：0.0 最严谨确定，1.0 最具发散性
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    print("正在呼叫大模型...\n")
    reply = ask_ai("用三句话向后端工程师解释什么是大模型 API。")
    print(reply)
