import os
from dotenv import load_dotenv

# 必须在导入 chromadb 或 huggingface 相关库【之前】加载环境变量！
load_dotenv()

# import os
# import chromadb
# from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
# from dotenv import load_dotenv
# from openai import OpenAI
#
# # 1. 加载环境变量
# load_dotenv()
# client = OpenAI(
#     api_key=os.getenv("OPENAI_API_KEY"),
#     base_url=os.getenv("OPENAI_BASE_URL")
# )
#
# # 2. 自定义在线 Embedding 函数（彻底告别本地下载大模型，且中文效果极佳）
# class OnlineEmbeddingFunction(EmbeddingFunction):
#     def __call__(self, input: Documents) -> Embeddings:
#         # 调用兼容 OpenAI 格式的向量化接口
#         # 注：如果报错模型不存在，可改为 "text-embedding-3-small" 或你中转站支持的向量模型名（如 "text-embedding-v3"、"BAAI/bge-m3"）
#         embed_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
#         response = client.embeddings.create(
#             model=embed_model,
#             input=input
#         )
#         # 提取返回结果中的浮点数数组（向量）
#         return [item.embedding for item in response.data]
#
# # 3. 初始化向量数据库，并绑定我们的在线向量化函数
# chroma_client = chromadb.Client()
# collection = chroma_client.create_collection(
#     name="company_knowledge_base",
#     embedding_function=OnlineEmbeddingFunction()
# )
#
# def build_knowledge_base():
#     documents = [
#         "【报销制度】员工出差住宿费标准：一线城市（北上广深）每人每天不超过 600 元，其他城市不超过 400 元。",
#         "【报销制度】餐饮补贴标准为每人每天 100 元，需提供正规增值税电子普通发票，抬头必须为公司全称。",
#         "【请假流程】年假需提前 3 个工作日在 OA 系统提交申请，由直属主管审批；病假需附带二级以上医院证明。",
#         "【服务器规范】生产环境数据库严禁在工作时间执行未经审批的 DELETE 或 UPDATE 语句，所有变更需走工单。"
#     ]
#     ids = ["doc_1", "doc_2", "doc_3", "doc_4"]
#
#     print("正在调用在线 API 将私有文档转化为向量并入库...")
#     collection.add(documents=documents, ids=ids)
#     print("✅ 知识库构建完成！（秒级完成，无需本地下载）\n")
#
# def ask_knowledge_base(question: str) -> str:
#     # 检索 Top 2 相关片段
#     results = collection.query(query_texts=[question], n_results=2)
#     retrieved_docs = results["documents"][0]
#     context = "\n".join(retrieved_docs)
#     print(f"🔍 [Debug] 检索到的相关知识片段：\n{context}\n")
#
#     prompt = f"""你是一个严谨的企业内部助手。请【严格仅根据】以下提供的参考资料回答用户问题。
# 如果参考资料中没有提到相关信息，请直接回答“知识库中未找到相关规定”，绝对不要自己编造！
#
# <参考资料>
# {context}
# </参考资料>
#
# 用户问题：{question}"""
#
#     response = client.chat.completions.create(
#         model=os.getenv("MODEL_NAME"),
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0.1
#     )
#     return response.choices[0].message.content
#
# if __name__ == "__main__":
#     build_knowledge_base()
#
#     q1 = "我下周要去上海出差，住酒店一晚最多能报多少钱？"
#     print(f"🙋 问题 1：{q1}")
#     print(f"🤖 回答 1：{ask_knowledge_base(q1)}\n" + "-"*50 + "\n")
#
#     q2 = "公司允许带宠物上班吗？"
#     print(f"🙋 问题 2：{q2}")
#     print(f"🤖 回答 2：{ask_knowledge_base(q2)}")
# import os
# import chromadb
# from chromadb.api.types import Documents, EmbeddingFunction, Embeddings
# from dotenv import load_dotenv
# from openai import OpenAI
#
# # 1. 加载环境变量
# load_dotenv()
# client = OpenAI(
#     api_key=os.getenv("OPENAI_API_KEY"),
#     base_url=os.getenv("OPENAI_BASE_URL")
# )
#
# # 2. 自定义在线 Embedding 函数（彻底告别本地下载大模型，且中文效果极佳）
# class OnlineEmbeddingFunction(EmbeddingFunction):
#     def __call__(self, input: Documents) -> Embeddings:
#         # 调用兼容 OpenAI 格式的向量化接口
#         # 注：如果报错模型不存在，可改为 "text-embedding-3-small" 或你中转站支持的向量模型名（如 "text-embedding-v3"、"BAAI/bge-m3"）
#         embed_model = os.getenv("EMBEDDING_MODEL", "text-embedding-3-small")
#         response = client.embeddings.create(
#             model=embed_model,
#             input=input
#         )
#         # 提取返回结果中的浮点数数组（向量）
#         return [item.embedding for item in response.data]
#
# # 3. 初始化向量数据库，并绑定我们的在线向量化函数
# chroma_client = chromadb.Client()
# collection = chroma_client.create_collection(
#     name="company_knowledge_base",
#     embedding_function=OnlineEmbeddingFunction()
# )
#
# def build_knowledge_base():
#     documents = [
#         "【报销制度】员工出差住宿费标准：一线城市（北上广深）每人每天不超过 600 元，其他城市不超过 400 元。",
#         "【报销制度】餐饮补贴标准为每人每天 100 元，需提供正规增值税电子普通发票，抬头必须为公司全称。",
#         "【请假流程】年假需提前 3 个工作日在 OA 系统提交申请，由直属主管审批；病假需附带二级以上医院证明。",
#         "【服务器规范】生产环境数据库严禁在工作时间执行未经审批的 DELETE 或 UPDATE 语句，所有变更需走工单。"
#     ]
#     ids = ["doc_1", "doc_2", "doc_3", "doc_4"]
#
#     print("正在调用在线 API 将私有文档转化为向量并入库...")
#     collection.add(documents=documents, ids=ids)
#     print("✅ 知识库构建完成！（秒级完成，无需本地下载）\n")
#
# def ask_knowledge_base(question: str) -> str:
#     # 检索 Top 2 相关片段
#     results = collection.query(query_texts=[question], n_results=2)
#     retrieved_docs = results["documents"][0]
#     context = "\n".join(retrieved_docs)
#     print(f"🔍 [Debug] 检索到的相关知识片段：\n{context}\n")
#
#     prompt = f"""你是一个严谨的企业内部助手。请【严格仅根据】以下提供的参考资料回答用户问题。
# 如果参考资料中没有提到相关信息，请直接回答“知识库中未找到相关规定”，绝对不要自己编造！
#
# <参考资料>
# {context}
# </参考资料>
#
# 用户问题：{question}"""
#
#     response = client.chat.completions.create(
#         model=os.getenv("MODEL_NAME"),
#         messages=[{"role": "user", "content": prompt}],
#         temperature=0.1
#     )
#     return response.choices[0].message.content
#
# if __name__ == "__main__":
#     build_knowledge_base()
#
#     q1 = "我下周要去上海出差，住酒店一晚最多能报多少钱？"
#     print(f"🙋 问题 1：{q1}")
#     print(f"🤖 回答 1：{ask_knowledge_base(q1)}\n" + "-"*50 + "\n")
#
#     q2 = "公司允许带宠物上班吗？"
#     print(f"🙋 问题 2：{q2}")
#     print(f"🤖 回答 2：{ask_knowledge_base(q2)}")
import os
# 确保镜像源生效（双保险）
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from openai import OpenAI

# 1. 加载环境变量与大模型客户端
load_dotenv()
llm_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# 2. 使用走国内镜像的中文轻量向量模型（约 90MB，首次运行满速下载后永久缓存本地）
print("正在加载本地中文向量模型（首次运行会自动从镜像站下载）...")
zh_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-small-zh-v1.5"
)

# 3. 初始化本地向量数据库
chroma_client = chromadb.Client()
collection = chroma_client.create_collection(
    name="company_knowledge_base",
    embedding_function=zh_embedding_fn
)

def build_knowledge_base():
    documents = [
        "【报销制度】员工出差住宿费标准：一线城市（北上广深）每人每天不超过 600 元，其他城市不超过 400 元。",
        "【报销制度】餐饮补贴标准为每人每天 100 元，需提供正规增值税电子普通发票，抬头必须为公司全称。",
        "【请假流程】年假需提前 3 个工作日在 OA 系统提交申请，由直属主管审批；病假需附带二级以上医院证明。",
        "【服务器规范】生产环境数据库严禁在工作时间执行未经审批的 DELETE 或 UPDATE 语句，所有变更需走工单。"
    ]
    ids = ["doc_1", "doc_2", "doc_3", "doc_4"]

    print("正在将私有文档转化为向量并存入 ChromaDB...")
    collection.add(documents=documents, ids=ids)
    print("✅ 知识库构建完成！\n")

def ask_knowledge_base(question: str) -> str:
    # 检索 Top 2 相关片段
    results = collection.query(query_texts=[question], n_results=2)
    retrieved_docs = results["documents"][0]
    context = "\n".join(retrieved_docs)
    print(f"🔍 [Debug] 检索到的相关知识片段：\n{context}\n")

    prompt = f"""你是一个严谨的企业内部助手。请【严格仅根据】以下提供的参考资料回答用户问题。
如果参考资料中没有提到相关信息，请直接回答“知识库中未找到相关规定”，绝对不要自己编造！

<参考资料>
{context}
</参考资料>

用户问题：{question}"""

    response = llm_client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1
    )
    return response.choices[0].message.content

if __name__ == "__main__":
    build_knowledge_base()

    q1 = "我下周要去上海出差，住酒店一晚最多能报多少钱？"
    print(f"🙋 问题 1：{q1}")
    print(f"🤖 回答 1：{ask_knowledge_base(q1)}\n" + "-"*50 + "\n")

    q2 = "公司允许带宠物上班吗？"
    print(f"🙋 问题 2：{q2}")
    print(f"🤖 回答 2：{ask_knowledge_base(q2)}")
