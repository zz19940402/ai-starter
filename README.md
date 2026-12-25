# ai-starter · 企业全能 AI 业务助手

从零搭建的 LLM 应用实战项目：一条链路走完 **大模型调用 → 结构化输出 → 流式输出 → RAG 知识库 → Function Calling 工具调用**，最终落地为一个 Streamlit 聊天助手「企业全能 AI 业务助手」——既能检索本地文档（RAG），也能用自然语言查询 SQLite 订单库（Tool Calling）。

## 功能特性

- **对话助手**：Streamlit Web 聊天界面，多轮对话，上下文自动裁剪（保留 System Prompt + 最近 10 条消息）
- **RAG 知识库**：ChromaDB 持久化向量库（`chroma_db/`）+ 本地中文向量模型 `BAAI/bge-small-zh-v1.5`，滑动窗口切片（250 / 50 重叠），回答带来源标注
- **知识库管理**：侧边栏实时显示片段总数，支持上传 `.md` / `.txt` 动态入库、清空对话历史
- **Tool Calling**：`search_manual`（查手册）与 `execute_sql`（查订单库）两个工具由模型自动路由，两轮请求完成「调工具 → 总结回答」
- **SQL 安全限制**：`execute_sql` 仅允许 `SELECT` 语句
- **OpenAI 兼容接口**：`OPENAI_BASE_URL` + `MODEL_NAME` 可指向任意兼容网关（OpenAI / 本地中转 / Ollama 等）

## 项目结构

```text
ai-starter/
├── src/ai_starter/
│   ├── app.py              # 主应用：Streamlit 企业全能 AI 业务助手（RAG + SQL Agent）
│   ├── rag_persistent.py   # RAG 持久化版：ChromaDB PersistentClient + knowledge.md
│   ├── rag_demo.py         # RAG 入门版：内存向量库 + 报销/请假制度示例
│   ├── sql_agent.py        # SQL Agent 命令行版：Function Calling 查询内存 SQLite
│   ├── json_demo.py        # 结构化输出：从工单文本提取 JSON
│   ├── stream_demo.py      # 流式输出：逐字打印
│   └── main.py             # 最基础的大模型调用
├── knowledge.md            # 示例知识库：《极光云数据库操作手册》
├── chroma_db/              # ChromaDB 持久化目录（运行后生成）
├── pyproject.toml          # 项目依赖（uv）
├── requirements.txt        # 依赖导出（pip 用）
└── .env                    # 本地环境变量（已 gitignore，勿提交）
```

## 快速开始

**环境要求**：Python >= 3.14（推荐用 [uv](https://docs.astral.sh/uv/) 管理）

```powershell
# 1. 安装依赖（任选其一）
uv sync                      # 推荐：按 uv.lock 还原
# 或
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

**配置环境变量**：在项目根目录新建 `.env`

```dotenv
OPENAI_API_KEY=your-api-key
OPENAI_BASE_URL=http://127.0.0.1:3065/v1   # 任意 OpenAI 兼容网关
MODEL_NAME=deepseek-v4.1-flash              # 换成你网关支持的模型名
HF_ENDPOINT=https://hf-mirror.com           # HuggingFace 国内镜像（首次下载向量模型用）
```

**启动主应用**

```powershell
uv run streamlit run src/ai_starter/app.py
# 或（已激活 venv）
streamlit run src/ai_starter/app.py
```

浏览器打开 http://localhost:8501 ，在左侧可上传 `.md` / `.txt` 扩充知识库；输入框可试：

- 「大表加索引有什么限制？」→ 触发 `search_manual`
- 「11 月已完成订单的总销售额是多少？」→ 触发 `execute_sql`

## 其他示例脚本

| 脚本 | 说明 | 运行 |
|---|---|---|
| `main.py` | 基础对话调用 | `uv run python src/ai_starter/main.py` |
| `stream_demo.py` | 流式输出 | `uv run python src/ai_starter/stream_demo.py` |
| `json_demo.py` | 工单文本 → JSON 结构化提取 | `uv run python src/ai_starter/json_demo.py` |
| `rag_demo.py` | 内存向量库 RAG 演示 | `uv run python src/ai_starter/rag_demo.py` |
| `rag_persistent.py` | 持久化 RAG（读取 `knowledge.md`） | `uv run python src/ai_starter/rag_persistent.py` |
| `sql_agent.py` | 命令行 SQL Agent | `uv run python src/ai_starter/sql_agent.py` |
| `app.py` | Streamlit 主应用 | `uv run streamlit run src/ai_starter/app.py` |

## 技术栈

- Python 3.14 · uv
- OpenAI Python SDK（兼容接口）
- ChromaDB + sentence-transformers（`BAAI/bge-small-zh-v1.5`）
- Streamlit
- SQLite（内存库，模拟订单业务数据）

## 说明

- 首次运行会从 `HF_ENDPOINT` 下载约 90MB 的向量模型并缓存到本地。
- `orders` 表是内存 SQLite，每次重启应用会重置为示例数据。
- `.env` 已被 `.gitignore` 忽略，请勿把密钥提交到仓库。
- 模型名与网关地址请按自己的环境调整，仓库里的值只是示例。
