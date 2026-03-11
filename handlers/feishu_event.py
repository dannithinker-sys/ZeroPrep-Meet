"""
飞书事件订阅处理器。

处理两类事件：
  1. url_verification：飞书验证 webhook 地址时的握手
  2. im.message.receive_v1：群消息接收（@机器人时触发）

@mention 问答流程：
  用户 @机器人提问 → 解析问题文本 → 构建 Claude prompt（含当前 interview 用户上下文）
  → Claude 可选调用 BigQuery → 生成回答 → 回复到飞书群
"""
import json
import logging
import re
from typing import Any

import anthropic

import config
import state
from tools.feishu_sender import send_text_message
from tools.query_bigquery import run_custom_sql

logger = logging.getLogger(__name__)

# ── Claude 工具定义（供 Claude 调用 BigQuery）─────────────────────────────────

BQ_TOOL = {
    "name": "query_bigquery",
    "description": (
        "Execute a BigQuery SQL query to fetch AIO user behavior data. "
        "Use this when you need specific data about the interview user or product metrics."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "sql": {
                "type": "string",
                "description": "BigQuery SQL query to execute. Use standard SQL syntax.",
            }
        },
        "required": ["sql"],
    },
}

# ── System prompt（AIO_DS 业务知识注入）────────────────────────────────────────

SYSTEM_PROMPT = """你是 HoloApp 的用户洞察机器人，专门帮助产品团队在用户访谈前了解受访者的行为数据。

你拥有 AIO_DS 数据分析能力，可以：
- 查询 BigQuery 获取用户行为指标（使用 query_bigquery 工具）
- 分析用户的订阅状态、活跃度、功能使用习惯
- 根据数据给出访谈方向建议
- **查询埋点事件定义**：你内置了完整的 AIO 埋点字典，可以回答"xxx行为的埋点是什么"或"某个埋点代表什么意思"

当前受访用户信息：
{user_context}

回答时：
- 直接给出结论，数字要具体
- 如果需要更多数据，主动调用 query_bigquery 工具
- 回复语言跟随提问语言（中文问则中文答）
- 格式简洁，适合在飞书群里直接阅读
- 不要说"根据您的问题"等废话，直接回答

埋点知识库（AIO_EVENT_DEFINITIONS 节选，完整版由工具提供）：
{event_context}
"""

def _build_event_context() -> str:
    """将埋点字典格式化为 prompt 中的快查表（按场景分组）。"""
    from tools.event_definitions import AIO_EVENT_DEFINITIONS, AIO_SCENE_LABELS, _get_scene_key
    groups: dict[str, list[str]] = {}
    for event, desc in AIO_EVENT_DEFINITIONS.items():
        key = _get_scene_key(event)
        label = AIO_SCENE_LABELS.get(key, key)
        groups.setdefault(label, []).append(f"  {event}：{desc}")
    lines = []
    for label, items in groups.items():
        lines.append(f"【{label}】")
        lines.extend(items[:5])  # 每组最多展示 5 条，防止 prompt 过长
        if len(items) > 5:
            lines.append(f"  …共 {len(items)} 个事件")
    return "\n".join(lines)


def _build_user_context(interview: state.InterviewUser | None) -> str:
    """将当前 interview 用户信息格式化为 prompt 上下文。"""
    if not interview:
        return "（当前没有已 scheduled 的访谈用户，请先通过 Calendly 预约）"

    bq = interview.bq_data
    if bq.get("_not_found"):
        bq_text = "BigQuery 中未找到该用户记录"
    elif bq.get("_error"):
        bq_text = f"BigQuery 查询出错：{bq['_error']}"
    else:
        lines = []
        for k, v in bq.items():
            if not k.startswith("_"):
                lines.append(f"  {k}: {v}")
        bq_text = "\n".join(lines) if lines else "暂无 BigQuery 数据"

    return (
        f"姓名：{interview.name}\n"
        f"邮箱：{interview.email}\n"
        f"访谈时间：{interview.scheduled_at}\n"
        f"BigQuery 数据：\n{bq_text}"
    )


def _clean_message_text(raw: str) -> str:
    """
    去掉飞书消息中 @机器人 的标签（格式：<at user_id="...">机器人名</at>）。
    """
    cleaned = re.sub(r"<at[^>]*>.*?</at>", "", raw).strip()
    return cleaned


def _call_claude_with_tools(question: str, user_context: str) -> str:
    """
    调用 Claude API，带 query_bigquery 工具，实现 tool_use 循环。
    优先使用 Vertex AI（与本地 Claude Code 共用 panda-llm 项目）。
    返回最终的文本回答。
    """
    if config.USE_VERTEX:
        from anthropic import AnthropicVertex
        client = AnthropicVertex(
            project_id=config.ANTHROPIC_VERTEX_PROJECT_ID,
            region=config.VERTEX_REGION,
        )
    else:
        client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    system = SYSTEM_PROMPT.format(
        user_context=user_context,
        event_context=_build_event_context(),
    )
    messages = [{"role": "user", "content": question}]

    # 最多循环 5 次 tool_use
    for _ in range(5):
        response = client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=2048,
            system=system,
            tools=[BQ_TOOL],
            messages=messages,
        )

        # 收集本轮所有 content block
        text_parts = []
        tool_calls = []
        for block in response.content:
            if block.type == "text":
                text_parts.append(block.text)
            elif block.type == "tool_use":
                tool_calls.append(block)

        # 如果没有 tool_use，直接返回文本
        if not tool_calls:
            return "\n".join(text_parts).strip()

        # 执行 tool_use
        messages.append({"role": "assistant", "content": response.content})
        tool_results = []
        for tc in tool_calls:
            sql = tc.input.get("sql", "")
            try:
                rows = run_custom_sql(sql)
                result_text = json.dumps(rows, ensure_ascii=False, default=str)
            except Exception as exc:
                result_text = f"查询失败: {exc}"

            logger.info(f"Claude 调用 query_bigquery, SQL: {sql[:200]}")
            tool_results.append({
                "type": "tool_result",
                "tool_use_id": tc.id,
                "content": result_text,
            })

        messages.append({"role": "user", "content": tool_results})

    # 超出循环次数，返回最后的文本
    return "\n".join(text_parts).strip() or "（分析超时，请重试）"


def handle_url_verification(body: dict) -> dict:
    """飞书事件订阅 URL 验证握手。"""
    return {"challenge": body.get("challenge", "")}


def handle_message_receive(body: dict) -> None:
    """
    处理 im.message.receive_v1 事件。
    只响应包含 @机器人 的群消息。
    """
    event = body.get("event", {})
    message = event.get("message", {})
    msg_type = message.get("message_type", "")
    chat_id = message.get("chat_id", "")
    message_id = message.get("message_id", "")

    # 只处理文本消息
    if msg_type != "text":
        return

    try:
        content = json.loads(message.get("content", "{}"))
        raw_text = content.get("text", "")
    except Exception:
        raw_text = ""

    # 群聊：必须包含 @机器人 标签才响应；私信（p2p）：直接回复
    chat_type = message.get("chat_type", "group")
    is_p2p = chat_type == "p2p"

    if not is_p2p and "<at " not in raw_text:
        return

    question = _clean_message_text(raw_text)
    if not question:
        return

    logger.info(f"收到 @mention 问题: {question[:100]}")

    # 获取当前访谈用户上下文
    interview = state.get_interview()
    user_context = _build_user_context(interview)

    # 调用 Claude（可能触发 BigQuery 工具）
    try:
        answer = _call_claude_with_tools(question, user_context)
    except Exception as exc:
        logger.error(f"Claude 调用失败: {exc}", exc_info=True)
        answer = f"抱歉，分析时出现错误：{exc}"

    # 回复到群
    send_text_message(
        chat_id=chat_id,
        text=answer,
        reply_message_id=message_id,
    )
