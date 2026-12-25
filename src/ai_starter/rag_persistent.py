import os
from pathlib import Path

# 屏蔽 Windows 符号链接警告，保持控制台清爽
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from openai import OpenAI

# 1. 初始化配置
load_dotenv()
llm_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 2. 初始化本地中文向量模型
zh_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="BAAI/bge-small-zh-v1.5"
)

# 3. 核心升级一：使用 PersistentClient 将向量数据持久化到本地硬盘目录（./chroma_db）
chroma_client = chromadb.PersistentClient(path=str(PROJECT_ROOT / "chroma_db"))
collection = chroma_client.get_or_create_collection(
    name="product_manual",
    embedding_function=zh_embedding_fn
)

def chunk_text(text: str, chunk_size: int = 200, overlap: int = 40) -> list[str]:
    """
    核心升级二：滑动窗口文本切片（Chunking）
    - chunk_size: 每个切片的最大字符数
    - overlap: 相邻切片的重叠字符数（防止一句话刚好在切分点被腰斩，丢失上下文语义）
    """
    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        # 每次向前移动 (chunk_size - overlap) 的步长
        start += (chunk_size - overlap)
    return chunks

def ingest_file(file_path: str):
    """读取真实文件 -> 切片 -> 存入硬盘向量库"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"找不到文件: {file_path}，请先在项目根目录创建它！")

    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read()

    chunks = chunk_text(content, chunk_size=200, overlap=40)
    print(f"📄 文件《{file_path}》共切分为 {len(chunks)} 个知识块。")

    # 生成唯一 ID（结合文件名与序号，支持幂等覆盖更新）
    ids = [f"{os.path.basename(file_path)}_chunk_{i}" for i in range(len(chunks))]
    # 附加元数据（Metadata），用于后续回答时溯源
    metadatas = [{"source": file_path, "chunk_index": i} for i in range(len(chunks))]

    # upsert = update + insert，重复运行不会报错，而是覆盖更新
    collection.upsert(documents=chunks, ids=ids, metadatas=metadatas)
    print("💾 向量数据已成功落盘保存至 ./chroma_db 目录！\n")

def query_manual(question: str) -> str:
    """从硬盘向量库检索并回答"""
    results = collection.query(query_texts=[question], n_results=2)

    retrieved_docs = results["documents"][0]
    retrieved_metas = results["metadatas"][0]

    # 组装带来源标注的上下文
    context_parts = []
    for doc, meta in zip(retrieved_docs, retrieved_metas):
        context_parts.append(f"[来源: {meta['source']} | 片段 #{meta['chunk_index']}]\n{doc}")
    context = "\n\n".join(context_parts)

    print(f"🔍 [Debug] 命中片段：\n{context}\n")

    prompt = f"""你是一个专业的技术支持助手。请严格根据以下参考资料回答问题，并在回答末尾注明参考来源编号。
如果资料中未提及，请直接说明“手册中未找到相关内容”。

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
    # 自动定位到当前文件往上退 3 级的目录（即 D:\MyAppPrograms\ai-starter\ai-starter）
    # PROJECT_ROOT = Path(__file__).resolve().parents[2]
    doc_path = PROJECT_ROOT / "knowledge.md"

    # 打印出来让你亲眼确认一下路径是否正确
    print(f"📂 正在尝试读取的完整路径: {doc_path}")

    ingest_file(str(doc_path))

    question = "线上大表要加索引有什么限制？误删了数据多久能恢复？"
    print(f"🙋 提问：{question}\n")
    answer = query_manual(question)
    print(f"🤖 回答：\n{answer}")
