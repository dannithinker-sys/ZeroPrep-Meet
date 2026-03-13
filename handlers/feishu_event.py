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
        "Execute a BigQuery SQL query to fetch user behavior data. "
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

SYSTEM_PROMPT = """You are a user research assistant for {product_name}. You help the product team understand interviewees' behavior data before user interviews.

You can:
- Query BigQuery for user behavior metrics (use the query_bigquery tool)
- Analyze subscription status, activity levels, and feature usage patterns
- Suggest interview directions based on data
- Answer questions about event definitions in the analytics system

Current interviewee context:
{user_context}

When responding:
- Lead with conclusions, be specific with numbers
- If more data is needed, proactively call the query_bigquery tool
- Match the language of the question (Chinese question → Chinese answer)
- Keep formatting concise and readable in a Feishu group chat
- Skip filler phrases, get straight to the answer

Event definitions reference:
{event_context}
"""

def _build_event_context() -> str:
    """Formats the event definitions dict into a quick-reference table for the prompt."""
    from tools.event_definitions import EVENT_DEFINITIONS, SCENE_LABELS, _get_scene_key
    groups: dict[str, list[str]] = {}
    for event, desc in EVENT_DEFINITIONS.items():
        key = _get_scene_key(event)
        label = SCENE_LABELS.get(key, key)
        groups.setdefault(label, []).append(f"  {event}: {desc}")
    lines = []
    for label, items in groups.items():
        lines.append(f"[{label}]")
        lines.extend(items[:5])
        if len(items) > 5:
            lines.append(f"  …{len(items)} events total")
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
        product_name=config.PRODUCT_NAME,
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

    answer = "暂不支持 AI 问答，数据已在卡片中展示。"

    # 回复到群
    send_text_message(
        chat_id=chat_id,
        text=answer,
        reply_message_id=message_id,
    )
