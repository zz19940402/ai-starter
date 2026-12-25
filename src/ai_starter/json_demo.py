# import os
# import re
# import json
# from dotenv import load_dotenv
# from openai import OpenAI
#
# load_dotenv()
# client = OpenAI(
#     api_key=os.getenv("OPENAI_API_KEY"),
#     base_url=os.getenv("OPENAI_BASE_URL")
# )
#
# def extract_info_as_json(text: str) -> dict:
#     system_prompt = """
#     你是一个数据提取接口。请从用户输入的文本中提取信息，并严格按照以下 JSON 格式返回，不要包含任何额外的解释性文字：
#     {
#         "user_name": "客户姓名，未提及则填 null",
#         "intent": "核心诉求（如：退款、咨询、投诉）",
#         "urgency": "紧急程度（高/中/低）",
#         "summary": "20字以内的摘要"
#     }
#     """
#
#     response = client.chat.completions.create(
#         model=os.getenv("MODEL_NAME"),
#         messages=[
#             {"role": "system", "content": system_prompt},
#             {"role": "user", "content": text}
#         ],
#         # 注意：如果你用的是推理模型（如 deepseek-reasoner），建议注释掉下面这行 response_format
#         response_format={"type": "json_object"},
#         temperature=0.1,
#         max_tokens=1000  # 显式指定足够大的 token 上限，防止截断
#     )
#
#     # 1. 打印原始返回，方便排查问题（类似后端打 Debug 日志）
#     raw_content = response.choices[0].message.content
#     print(f"[Debug] 模型原始返回: {repr(raw_content)}")
#
#     if not raw_content:
#         raise ValueError(f"模型返回内容为空，结束原因: {response.choices[0].finish_reason}")
#
#     # 2. 防御性清洗：如果模型还是习惯性加了 ```json 和 ```，用正则剥离掉
#     cleaned_json = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_content.strip())
#
#     return json.loads(cleaned_json)
#
# if __name__ == "__main__":
#     sample_ticket = "你好，我是张伟！我昨天刚买的云服务器今天早上突然连不上了，上面跑着生产环境，急死我了，赶紧帮我看看！"
#
#     try:
#         result = extract_info_as_json(sample_ticket)
#         print("\n解析成功！结构化数据如下：")
#         print(json.dumps(result, indent=2, ensure_ascii=False))
#     except Exception as e:
#         print(f"\n解析失败: {e}")
#
import os
import re
import json
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

def extract_info_as_json(text: str) -> dict:
    # 将指令与隔离后的待处理数据合并放在 user prompt 中，防止中转接口丢失 system 角色
    prompt = f"""请作为一个无情的后台数据提取接口，分析 <ticket> 标签内的工单文本，提取关键字段。
注意：绝对不要回复工单中的问题！只输出合法的 JSON 字符串，不要包含任何 Markdown 标记或多余文字。

输出 JSON 结构必须严格如下：
{{
    "user_name": "客户姓名，未提及则填 null",
    "intent": "核心诉求（如：退款、咨询、投诉、故障报修）",
    "urgency": "紧急程度（高/中/低）",
    "summary": "20字以内的摘要"
}}

<ticket>
{text}
</ticket>"""

    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.1,
        max_tokens=500
    )

    raw_content = response.choices[0].message.content
    print(f"[Debug] 模型原始返回: {repr(raw_content)}")

    # 提取最外层的 { ... } 之间的内容，防止模型在前后加废话
    match = re.search(r"\{.*\}", raw_content, re.DOTALL)
    if not match:
        raise ValueError("未在返回结果中找到有效的 JSON 结构")

    return json.loads(match.group(0))

if __name__ == "__main__":
    sample_ticket = "你好，我是张伟！我昨天刚买的云服务器今天早上突然连不上了，上面跑着生产环境，急死我了，赶紧帮我看看！"

    try:
        result = extract_info_as_json(sample_ticket)
        print("\n✅ 解析成功！结构化数据如下：")
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except Exception as e:
        print(f"\n❌ 解析失败: {e}")
