"""
Calendly Webhook 处理器。

事件类型：invitee.created（用户完成预约时触发）

流程：
  1. 验证签名
  2. 解析 invitee 信息（姓名、邮箱、时间）
  3. 查询 BigQuery 获取 AIO 用户行为数据
  4. Shuffle 选出本次负责访谈的人员并 @mention
  5. 调用 Claude 生成 2-3 个访谈问题建议
  6. 发送飞书卡片（测试模式→私信，正式→群）
"""
import hashlib
import hmac
import logging
import random
import time
from datetime import datetime, timezone, timedelta
from typing import Any

import anthropic

import config
import state
from state import InterviewUser
from tools.query_bigquery import fetch_user_profile, format_user_profile_for_card
from tools.feishu_sender import send_interview_card
from tools.feishu_user_lookup import lookup_email_by_name

logger = logging.getLogger(__name__)

CST = timezone(timedelta(hours=8))


# ── 签名验证 ──────────────────────────────────────────────────────────────────

def verify_calendly_signature(raw_body: bytes, signature_header: str) -> bool:
    if not config.CALENDLY_WEBHOOK_SECRET:
        logger.warning("CALENDLY_WEBHOOK_SECRET 未设置，跳过签名验证（仅限开发）")
        return True
    try:
        parts = dict(part.split("=", 1) for part in signature_header.split(","))
        timestamp = parts.get("t", "")
        v1_sig = parts.get("v1", "")
        ts = int(timestamp)
        if abs(time.time() - ts) > 300:
            logger.warning("Calendly webhook 时间戳过期")
            return False
        signed_payload = f"{timestamp}.{raw_body.decode()}"
        expected = hmac.HMAC(
            config.CALENDLY_WEBHOOK_SECRET.encode(),
            signed_payload.encode(),
            hashlib.sha256,
        ).hexdigest()
        return hmac.compare_digest(expected, v1_sig)
    except Exception as exc:
        logger.error(f"签名验证异常: {exc}")
        return False


# ── 工具函数 ──────────────────────────────────────────────────────────────────

def _parse_scheduled_time(start_time: str) -> str:
    try:
        dt = datetime.fromisoformat(start_time.replace("Z", "+00:00"))
        dt_cst = dt.astimezone(CST)
        return dt_cst.strftime("%Y-%m-%d %H:%M（北京时间）")
    except Exception:
        return start_time


def _shuffle_assignee() -> dict | None:
    """从 INTERVIEWERS 名单里随机选一个人。"""
    if not config.INTERVIEWERS:
        return None
    return random.choice(config.INTERVIEWERS)


def _get_claude_client():
    if config.USE_VERTEX:
        from anthropic import AnthropicVertex
        return AnthropicVertex(
            project_id=config.ANTHROPIC_VERTEX_PROJECT_ID,
            region=config.VERTEX_REGION,
        )
    return anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)


def _analyze_user_data(
    user_name: str,
    bq_data: dict[str, Any],
) -> tuple[list[str], list[str]]:
    """
    调用 Claude，一次性生成两部分内容：
    1. 数据洞察：这个用户最值得注意的 2-3 个数据点（用数字/事实说话）
    2. 访谈问题建议：2-3 个有针对性的问题

    返回 (insights, questions)
    """
    if not (config.USE_VERTEX or config.ANTHROPIC_API_KEY):
        return [], []

    data_lines = [
        f"  {k}: {v}"
        for k, v in bq_data.items()
        if not k.startswith("_") and v is not None
    ]
    data_text = "\n".join(data_lines) if data_lines else "暂无数据"

    prompt = f"""你是一个产品经理，正在准备对 AIO（All-in-One AI 学习助手）用户「{user_name}」进行用户访谈。

用户行为数据：
{data_text}

请完成两项任务，用分隔行 "---" 隔开，每行一条，直接输出内容不加序号：

【任务1：数据洞察】
挑出 2-3 个最能说明这个用户"画像"或"异常点"的数据事实，要求：
- 用数据说话，直接给结论（例如"近 7 日活跃 5 天，高于平均水平"）
- 指出值得关注的信号（超高活跃、即将到期、从未付费、AIO 重度用户等）
- 每条一句话，言简意赅，中文

---

【任务2：访谈问题建议】
基于上面的洞察，给出 2-3 个最值得问的访谈问题：
- 有针对性，结合用户实际数据
- 聚焦动机、痛点、或（不）续费原因
- 每个问题一行，中文"""

    try:
        client = _get_claude_client()
        response = client.messages.create(
            model=config.CLAUDE_MODEL,
            max_tokens=600,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.content[0].text.strip()

        parts = raw.split("---")
        insights_raw = parts[0].strip() if len(parts) > 0 else ""
        questions_raw = parts[1].strip() if len(parts) > 1 else ""

        insights = [l.strip() for l in insights_raw.split("\n") if l.strip()][:3]
        questions = [l.strip() for l in questions_raw.split("\n") if l.strip()][:3]
        return insights, questions
    except Exception as exc:
        logger.error(f"Claude 分析失败: {exc}")
        return [], []


# ── 主处理函数 ────────────────────────────────────────────────────────────────

def handle_invitee_created(payload: dict[str, Any]) -> None:
    event_data = payload.get("payload", {})

    # 真实 Calendly webhook：name/email 直接在 payload 顶层
    # 兼容旧版/手动测试 payload：name/email 在 payload.invitee 子对象里
    invitee = event_data.get("invitee", {})
    name = event_data.get("name") or invitee.get("name", "未知用户")
    email = event_data.get("email") or invitee.get("email", "")
    event_uri = event_data.get("uri") or invitee.get("uri", "")

    # start_time + Zoom 链接：从 scheduled_event 取
    scheduled_event = event_data.get("scheduled_event", {})
    start_time_raw = (
        scheduled_event.get("start_time", "")
        or (event_info.get("start_time", "") if isinstance(event_info, dict) else "")
    )
    scheduled_at = _parse_scheduled_time(start_time_raw) if start_time_raw else "待确认"

    # Zoom/视频会议链接：location.join_url 或 location.data.join_url
    location = scheduled_event.get("location") or event_data.get("location") or {}
    zoom_url = (
        location.get("join_url")
        or location.get("data", {}).get("join_url", "")
    ) if isinstance(location, dict) else ""

    logger.info(f"收到 Calendly 预约：{name} <{email}>，时间：{scheduled_at}，Zoom: {zoom_url or '无'}")

    # 1. 查 BigQuery（先用 Calendly 邮箱，找不到时按姓名兜底查飞书用户名单）
    bq_data: dict[str, Any] = {}
    bq_summary = "暂无数据（BigQuery 未配置或查询中）"
    queried_email = email

    if email:
        bq_data = fetch_user_profile(email)

    if bq_data.get("_not_found") and name:
        # Calendly 邮箱在系统里查不到 → 按姓名去飞书用户名单找系统邮箱
        logger.info(f"Calendly 邮箱 {email!r} 在 BQ 中未找到，尝试按姓名 {name!r} 查飞书用户名单")
        fallback_email = lookup_email_by_name(name)
        if fallback_email and fallback_email.lower() != email.lower():
            logger.info(f"兜底邮箱: {fallback_email}，重新查询 BQ")
            bq_data = fetch_user_profile(fallback_email)
            queried_email = fallback_email

    bq_summary = format_user_profile_for_card(bq_data)

    # 2. Shuffle 选负责人
    assignee = _shuffle_assignee()
    if assignee:
        logger.info(f"本次访谈负责人：{assignee['name']}")
    else:
        logger.info("INTERVIEWERS 未配置，不 @mention 任何人")

    # 3. Claude 生成数据洞察 + 访谈问题
    insights: list[str] = []
    questions: list[str] = []
    if not bq_data.get("_not_found") and not bq_data.get("_error"):
        insights, questions = _analyze_user_data(name, bq_data)
        logger.info(f"生成了 {len(insights)} 条数据洞察，{len(questions)} 个访谈问题")

    # 4. 更新全局状态
    state.set_interview(InterviewUser(
        name=name,
        email=email,
        scheduled_at=scheduled_at,
        calendly_event_uri=event_uri,
        bq_data=bq_data,
    ))

    # 5. 发送飞书卡片
    send_interview_card(
        name=name,
        email=email,
        scheduled_at=scheduled_at,
        zoom_url=zoom_url,
        bq_summary=bq_summary,
        assignee=assignee,
        insights=insights,
        questions=questions,
    )
    logger.info("飞书访谈公告已发送")
