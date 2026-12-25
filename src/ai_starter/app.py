# import os
# import json
# import sqlite3
# from pathlib import Path
#
# os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
# os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")
#
# import streamlit as st
# import chromadb
# from chromadb.utils import embedding_functions
# from dotenv import load_dotenv
# from openai import OpenAI
#
# # 1. 页面基础配置
# st.set_page_config(page_title="企业全能 AI 业务助手", page_icon="🤖", layout="centered")
# st.title("🤖 企业全能 AI 业务助手")
# st.caption("已挂载：极光云数据库操作手册 (RAG) + 实时订单数据库 (SQL Agent)")
#
# # 2. 初始化客户端与资源（使用 @st.cache_resource 保证网页刷新时只加载一次模型，类似后端单例模式）
# @st.cache_resource
# def init_resources():
#     load_dotenv()
#     client = OpenAI(
#         api_key=os.getenv("OPENAI_API_KEY"),
#         base_url=os.getenv("OPENAI_BASE_URL")
#     )
#
#     # 初始化向量库
#     PROJECT_ROOT = Path(__file__).resolve().parents[2]
#     zh_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
#         model_name="BAAI/bge-small-zh-v1.5"
#     )
#     chroma_client = chromadb.PersistentClient(path=str(PROJECT_ROOT / "chroma_db"))
#     collection = chroma_client.get_or_create_collection(
#         name="product_manual",
#         embedding_function=zh_embedding_fn
#     )
#
#     # 初始化模拟 SQLite 数据库（check_same_thread=False 允许 Streamlit 多线程访问）
#     conn = sqlite3.connect(":memory:", check_same_thread=False)
#     cursor = conn.cursor()
#     cursor.execute("""
#         CREATE TABLE orders (
#             id INTEGER PRIMARY KEY, product_name TEXT, category TEXT,
#             amount REAL, order_date TEXT, status TEXT
#         )
#     """)
#     mock_data = [
#         (1, "极光云服务器 4核8G", "云计算", 1200.0, "2026-11-05", "已完成"),
#         (2, "高速对象存储 1TB", "存储", 300.0, "2026-11-12", "已完成"),
#         (3, "企业级数据库独享版", "数据库", 4500.0, "2026-11-20", "已完成"),
#         (4, "极光云服务器 8核16G", "云计算", 2400.0, "2026-12-01", "已退款"),
#         (5, "高防 DDoS 流量包", "安全", 1800.0, "2026-12-10", "已完成"),
#     ]
#     cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", mock_data)
#     conn.commit()
#
#     return client, collection, conn
#
# llm_client, collection, db_conn = init_resources()
#
# # 3. 定义两个核心工具（工具一：查知识库；工具二：查 SQL 数据库）
# def search_manual(query: str) -> str:
#     results = collection.query(query_texts=[query], n_results=2)
#     docs = results["documents"][0]
#     return "\n\n".join(docs) if docs else "知识库中未找到相关内容。"
#
# def execute_sql(sql_query: str) -> str:
#     if not sql_query.strip().upper().startswith("SELECT"):
#         return json.dumps({"error": "安全拦截：仅允许执行 SELECT 查询"}, ensure_ascii=False)
#     try:
#         cursor = db_conn.cursor()
#         cursor.execute(sql_query)
#         rows = cursor.fetchall()
#         cols = [desc[0] for desc in cursor.description]
#         return json.dumps([dict(zip(cols, r)) for r in rows], ensure_ascii=False)
#     except Exception as e:
#         return json.dumps({"error": str(e)}, ensure_ascii=False)
#
# # 工具路由清单
# tools = [
#     {
#         "type": "function",
#         "function": {
#             "name": "search_manual",
#             "description": "查询《极光云数据库操作手册》，包含集群扩容规范、慢查询索引优化、备份与灾难恢复等技术文档。",
#             "parameters": {
#                 "type": "object",
#                 "properties": {"query": {"type": "string", "description": "搜索关键词或问题"}},
#                 "required": ["query"]
#             }
#         }
#     },
#     {
#         "type": "function",
#         "function": {
#             "name": "execute_sql",
#             "description": "查询订单数据库 orders 表（字段: id, product_name, category, amount, order_date, status[已完成/已退款]）。",
#             "parameters": {
#                 "type": "object",
#                 "properties": {"sql_query": {"type": "string", "description": "SQLite SELECT 语句"}},
#                 "required": ["sql_query"]
#             }
#         }
#     }
# ]
#
# # 4. 初始化网页对话历史（类似后端 Session 存储）
# if "messages" not in st.session_state:
#     st.session_state.messages = [
#         {"role": "system", "content": "你是企业全能助手。遇到技术规范问题请调用 search_manual 查手册；遇到订单金额或销售数据问题请调用 execute_sql 查数据库。"}
#     ]
#
# # 渲染历史聊天记录（跳过 system 消息）
# for msg in st.session_state.messages:
#     if msg["role"] in ["user", "assistant"] and msg.get("content"):
#         with st.chat_message(msg["role"]):
#             st.markdown(msg["content"])
#
# # 5. 处理用户输入
# if user_input := st.chat_input("试试问我：大表加索引有什么限制？或者 11月销售额是多少？"):
#     # 显示用户消息
#     st.session_state.messages.append({"role": "user", "content": user_input})
#     with st.chat_message("user"):
#         st.markdown(user_input)
#
#     # AI 思考与工具调度
#     with st.chat_message("assistant"):
#         with st.spinner("正在思考并检索数据..."):
#             response = llm_client.chat.completions.create(
#                 model=os.getenv("MODEL_NAME"),
#                 messages=st.session_state.messages,
#                 tools=tools,
#                 tool_choice="auto"
#             )
#             msg = response.choices[0].message
#
#             # 如果触发了工具调用
#             if msg.tool_calls:
#                 #按类型顺序执行读写
#                 # st.session_state.messages.append(msg)
#                 #如果一次性问很多问题，它的读写会因数据不一致报错
#                 st.session_state.messages.append(msg.model_dump())
#                 for tool_call in msg.tool_calls:
#                     fn_name = tool_call.function.name
#                     args = json.loads(tool_call.function.arguments)
#
#                     # 在网页上展示折叠的“思考与调用过程”，极具产品质感！
#                     with st.status(f"🛠️ 正在调用工具: `{fn_name}`", expanded=False) as status:
#                         st.write("传入参数：", args)
#                         if fn_name == "search_manual":
#                             tool_res = search_manual(args["query"])
#                         elif fn_name == "execute_sql":
#                             tool_res = execute_sql(args["sql_query"])
#                         st.write("返回结果：", tool_res)
#                         status.update(label=f"✅ 工具 `{fn_name}` 调用完成", state="complete")
#
#                     st.session_state.messages.append({
#                         "role": "tool",
#                         "tool_call_id": tool_call.id,
#                         "content": tool_res
#                     })
#
#                 # 第二轮请求总结最终答案
#                 final_res = llm_client.chat.completions.create(
#                     model=os.getenv("MODEL_NAME"),
#                     messages=st.session_state.messages
#                 )
#                 reply = final_res.choices[0].message.content
#             else:
#                 reply = msg.content
#
#             st.markdown(reply)
#             st.session_state.messages.append({"role": "assistant", "content": reply})
import os
import json
import sqlite3
from pathlib import Path

# os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
# os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")

import streamlit as st
import chromadb
from chromadb.utils import embedding_functions
from dotenv import load_dotenv
from openai import OpenAI

# 1. 页面配置
st.set_page_config(page_title="企业全能 AI 业务助手", page_icon="🤖", layout="wide")

# 在 app.py 的 st.set_page_config(...) 之后加上这几行即可实现登录拦截：
if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

if not st.session_state.authenticated:
    pwd = st.text_input("请输入访问密码以解锁 AI 助手：", type="password")
    if pwd == os.getenv("APP_PASSWORD", "123456"):
        st.session_state.authenticated = True
        st.rerun()
    elif pwd:
        st.error("密码错误")
    st.stop()  # 密码未通过前，阻断后续页面渲染和 API 调用

# 2. 初始化核心单例资源
@st.cache_resource
def init_resources():
    load_dotenv()
    client = OpenAI(
        api_key=os.getenv("OPENAI_API_KEY"),
        base_url=os.getenv("OPENAI_BASE_URL")
    )

    PROJECT_ROOT = Path(__file__).resolve().parents[2]
    zh_embedding_fn = embedding_functions.SentenceTransformerEmbeddingFunction(
        model_name="BAAI/bge-small-zh-v1.5"
    )
    chroma_client = chromadb.PersistentClient(path=str(PROJECT_ROOT / "chroma_db"))
    collection = chroma_client.get_or_create_collection(
        name="product_manual",
        embedding_function=zh_embedding_fn
    )

    conn = sqlite3.connect(":memory:", check_same_thread=False)
    cursor = conn.cursor()
    cursor.execute("""
                   CREATE TABLE orders (
                                           id INTEGER PRIMARY KEY, product_name TEXT, category TEXT,
                                           amount REAL, order_date TEXT, status TEXT
                   )
                   """)
    mock_data = [
        (1, "极光云服务器 4核8G", "云计算", 1200.0, "2026-11-05", "已完成"),
        (2, "高速对象存储 1TB", "存储", 300.0, "2026-11-12", "已完成"),
        (3, "企业级数据库独享版", "数据库", 4500.0, "2026-11-20", "已完成"),
        (4, "极光云服务器 8核16G", "云计算", 2400.0, "2026-12-01", "已退款"),
        (5, "高防 DDoS 流量包", "安全", 1800.0, "2026-12-10", "已完成"),
    ]
    cursor.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", mock_data)
    conn.commit()

    return client, collection, conn

llm_client, collection, db_conn = init_resources()

# 3. 文本切片与动态入库函数
def chunk_text(text: str, chunk_size: int = 250, overlap: int = 50) -> list[str]:
    chunks = []
    start = 0
    while start < len(text):
        chunk = text[start:start + chunk_size].strip()
        if chunk:
            chunks.append(chunk)
        start += (chunk_size - overlap)
    return chunks

def ingest_uploaded_file(filename: str, content: str) -> int:
    chunks = chunk_text(content)
    if not chunks:
        return 0
    ids = [f"{filename}_chunk_{i}" for i in range(len(chunks))]
    metadatas = [{"source": filename, "chunk_index": i} for i in range(len(chunks))]
    collection.upsert(documents=chunks, ids=ids, metadatas=metadatas)
    return len(chunks)

# 4. 侧边栏设计（知识库管理 + 会话控制）
with st.sidebar:
    st.header("📚 知识库管理中心")
    st.metric(label="当前向量库知识片段总数", value=f"{collection.count()} 条")

    uploaded_file = st.file_uploader("上传新文档扩充知识库", type=["md", "txt"])
    if uploaded_file is not None:
        if st.button("🚀 切片并存入向量库", use_container_width=True):
            with st.spinner("正在向量化入库..."):
                text_content = uploaded_file.read().decode("utf-8")
                count = ingest_uploaded_file(uploaded_file.name, text_content)
                st.success(f"成功入库《{uploaded_file.name}》，新增 {count} 个片段！")
                st.rerun()  # 刷新页面更新顶部知识片段计数器

    st.divider()
    st.header("⚙️ 会话控制")
    if st.button("🗑️ 清空当前对话历史", use_container_width=True):
        st.session_state.messages = [st.session_state.messages[0]]
        st.rerun()

# 5. 工具定义
def search_manual(query: str) -> str:
    results = collection.query(query_texts=[query], n_results=3)
    docs = results["documents"][0]
    metas = results["metadatas"][0]
    if not docs:
        return "知识库中未找到相关内容。"
    return "\n\n".join([f"[来源: {m.get('source', '未知')}]\n{d}" for d, m in zip(docs, metas)])

def execute_sql(sql_query: str) -> str:
    if not sql_query.strip().upper().startswith("SELECT"):
        return json.dumps({"error": "安全拦截：仅允许执行 SELECT 查询"}, ensure_ascii=False)
    try:
        cursor = db_conn.cursor()
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        cols = [desc[0] for desc in cursor.description]
        return json.dumps([dict(zip(cols, r)) for r in rows], ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": str(e)}, ensure_ascii=False)

tools = [
    {
        "type": "function",
        "function": {
            "name": "search_manual",
            "description": "检索本地知识库文档（包含用户上传的各类文档以及数据库操作手册）。",
            "parameters": {
                "type": "object",
                "properties": {"query": {"type": "string", "description": "搜索关键词或问题"}},
                "required": ["query"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "execute_sql",
            "description": "查询订单数据库 orders 表（字段: id, product_name, category, amount, order_date, status[已完成/已退款]）。",
            "parameters": {
                "type": "object",
                "properties": {"sql_query": {"type": "string", "description": "SQLite SELECT 语句"}},
                "required": ["sql_query"]
            }
        }
    }
]

# 6. 主界面与对话逻辑
st.title("🤖 企业全能 AI 业务助手")
st.caption("支持动态上传文档构建 RAG 知识库 + 自然语言实时查询 SQL 数据库")

SYSTEM_PROMPT = "你是企业全能助手。遇到文档或技术规范问题请调用 search_manual 检索（回答时注明来源文件名）；遇到订单金额或销售数据问题请调用 execute_sql 查数据库。"

if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "system", "content": SYSTEM_PROMPT}]

for msg in st.session_state.messages:
    if msg["role"] in ["user", "assistant"] and msg.get("content"):
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

# 工程优化：构建发给大模型的上下文窗口（保留 System Prompt + 最近 10 条消息，防止 Token 无限膨胀）
def get_trimmed_messages(messages: list[dict], max_history: int = 10) -> list[dict]:
    if len(messages) <= max_history + 1:
        return messages
    # 切片时注意避免截断在 tool 消息中间，保证从 user 消息开始
    recent = messages[-max_history:]
    while recent and recent[0]["role"] == "tool":
        recent.pop(0)
    return [messages[0]] + recent

if user_input := st.chat_input("输入问题，或先在左侧上传一份你的 Markdown / 文本文件..."):
    st.session_state.messages.append({"role": "user", "content": user_input})
    with st.chat_message("user"):
        st.markdown(user_input)

    with st.chat_message("assistant"):
        with st.spinner("正在思考与调度工具..."):
            context_messages = get_trimmed_messages(st.session_state.messages)
            response = llm_client.chat.completions.create(
                model=os.getenv("MODEL_NAME"),
                messages=context_messages,
                tools=tools,
                tool_choice="auto"
            )
            msg = response.choices[0].message

            if msg.tool_calls:
                st.session_state.messages.append(msg.model_dump())
                for tool_call in msg.tool_calls:
                    fn_name = tool_call.function.name
                    args = json.loads(tool_call.function.arguments)

                    with st.status(f"🛠️ 调用工具: `{fn_name}`", expanded=False) as status:
                        st.write("参数：", args)
                        if fn_name == "search_manual":
                            tool_res = search_manual(args["query"])
                        elif fn_name == "execute_sql":
                            tool_res = execute_sql(args["sql_query"])
                        st.write("结果：", tool_res)
                        status.update(label=f"✅ `{fn_name}` 执行完成", state="complete")

                    st.session_state.messages.append({
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_res
                    })

                final_res = llm_client.chat.completions.create(
                    model=os.getenv("MODEL_NAME"),
                    messages=get_trimmed_messages(st.session_state.messages)
                )
                reply = final_res.choices[0].message.content
            else:
                reply = msg.content

            st.markdown(reply)
            st.session_state.messages.append({"role": "assistant", "content": reply})
