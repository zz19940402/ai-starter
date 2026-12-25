import os
import json
import sqlite3
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_BASE_URL")
)

# 1. 初始化模拟业务数据库（内存 SQLite）
def init_mock_db() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    cursor = conn.cursor()
    cursor.execute("""
                   CREATE TABLE orders (
                                           id INTEGER PRIMARY KEY,
                                           product_name TEXT,
                                           category TEXT,
                                           amount REAL,
                                           order_date TEXT,
                                           status TEXT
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
    return conn

# 2. 定义供 AI 调用的本地工具函数（后端安全防御：只允许执行 SELECT 查询！）
def execute_read_only_sql(conn: sqlite3.Connection, sql_query: str) -> str:
    print(f"⚙️ [后端执行SQL] 正在执行: {sql_query}")
    clean_sql = sql_query.strip().upper()
    if not clean_sql.startswith("SELECT"):
        return json.dumps({"error": "安全拦截：仅允许执行 SELECT 查询语句！"}, ensure_ascii=False)

    try:
        cursor = conn.cursor()
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [desc[0] for desc in cursor.description]
        # 组装成字典列表方便序列化
        result = [dict(zip(columns, row)) for row in rows]
        return json.dumps(result, ensure_ascii=False)
    except Exception as e:
        return json.dumps({"error": f"SQL 语法或执行错误: {str(e)}"}, ensure_ascii=False)

# 3. 向大模型描述我们的工具（Tool Schema，相当于接口文档）
tools = [
    {
        "type": "function",
        "function": {
            "name": "execute_read_only_sql",
            "description": """查询公司订单数据库。表结构如下：
            表名: orders
            字段: id (整数), product_name (商品名称), category (分类: 云计算/存储/数据库/安全), amount (金额), order_date (日期 YYYY-MM-DD), status (状态: 已完成/已退款)""",
            "parameters": {
                "type": "object",
                "properties": {
                    "sql_query": {
                        "type": "string",
                        "description": "标准 SQLite SELECT 查询语句"
                    }
                },
                "required": ["sql_query"]
            }
        }
    }
]

def ask_data_agent(conn: sqlite3.Connection, user_question: str) -> str:
    messages = [
        {"role": "system", "content": "你是一个专业的数据分析助手。请通过调用数据库查询工具来回答用户的业务数据问题，注意过滤掉已退款的订单（除非用户明确询问退款）。"},
        {"role": "user", "content": user_question}
    ]

    # 第一轮请求：让大模型决定是否需要调用工具
    response = client.chat.completions.create(
        model=os.getenv("MODEL_NAME"),
        messages=messages,
        tools=tools,
        tool_choice="auto"
    )

    response_msg = response.choices[0].message

    # 判断大模型是否触发了工具调用
    if response_msg.tool_calls:
        # 必须把大模型的“调用请求消息”原封不动追加进对话历史
        messages.append(response_msg)

        for tool_call in response_msg.tool_calls:
            if tool_call.function.name == "execute_read_only_sql":
                # 解析大模型生成的参数
                args = json.loads(tool_call.function.arguments)
                sql_to_run = args.get("sql_query")

                # 在本地执行真正的 SQL 查询
                db_result = execute_read_only_sql(conn, sql_to_run)
                print(f"📊 [数据库返回] {db_result}\n")

                # 把数据库查询结果作为 tool 角色的消息塞回对话历史
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": db_result
                })

        # 第二轮请求：让大模型结合数据库查出的真实结果，生成最终人类可读的回答
        final_response = client.chat.completions.create(
            model=os.getenv("MODEL_NAME"),
            messages=messages
        )
        return final_response.choices[0].message.content
    else:
        return response_msg.content

if __name__ == "__main__":
    db_conn = init_mock_db()

    q = "帮我统计一下 11 月份所有已完成订单的总销售额是多少？哪个商品卖得最贵？"
    print(f"🙋 用户提问：{q}\n")
    answer = ask_data_agent(db_conn, q)
    print(f"🤖 最终回答：\n{answer}")
