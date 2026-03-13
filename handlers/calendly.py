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

import config
import state


def _analyze_user_data(user_name: str, bq_data: dict[str, Any]) -> list[str]:
    """用 Groq (Llama) 生成数据洞察，返回 insights 列表；失败返回单条错误提示。"""
    if not config.GROQ_API_KEY:
        return ["❌ GROQ_API_KEY 未配置"]

    from groq import Groq
    data_lines = [f"  {k}: {v}" for k, v in bq_data.items() if not k.startswith("_") and v is not None]
    data_text = "\n".join(data_lines) if data_lines else "暂无数据"

    prompt = f"""You are a product manager preparing for a user interview with a user of {config.PRODUCT_NAME}.

User behavior data:
{data_text}

Output exactly 3 data insights, one per line, no numbering, no merging. Example format:
Active 6 out of the last 7 days — heavy user
Used image solving 147 times, far more than AI practice at 89
Monthly subscriber, renewal intent worth exploring"""

    try:
        client = Groq(api_key=config.GROQ_API_KEY)
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            max_tokens=300,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response.choices[0].message.content.strip()
        insights = [l.strip() for l in raw.split("\n") if l.strip()][:3]
        return insights if insights else ["❌ AI 返回内容为空"]
    except Exception as exc:
        logger.error(f"Groq 分析失败: {exc}")
        return [f"❌ AI 分析失败: {str(exc)[:60]}"]
from state import InterviewUser
from tools.query_bigquery import fetch_user_profile, format_user_profile_for_card
from tools.feishu_sender import send_interview_card
from tools.feishu_user_lookup import lookup_email_by_name
from tools.feishu_calendar import create_interview_event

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

    # 3. Groq 生成数据洞察
    if bq_data.get("_not_found"):
        insights = ["❌ 系统中未找到该用户"]
    elif bq_data.get("_error"):
        insights = [f"❌ BigQuery 查询失败: {str(bq_data.get('_error', ''))[:60]}"]
    else:
        insights = _analyze_user_data(name, bq_data)

    # 4. 更新全局状态
    state.set_interview(InterviewUser(
        name=name,
        email=email,
        scheduled_at=scheduled_at,
        calendly_event_uri=event_uri,
        bq_data=bq_data,
    ))

    # 5. Create Feishu calendar event (default attendee + assignee)
    if start_time_raw:
        create_interview_event(
            user_name=name,
            scheduled_at_iso=start_time_raw,
            zoom_url=zoom_url,
            bq_summary=bq_summary,
            assignee=assignee,
        )

    # 6. 发送飞书卡片
    send_interview_card(
        name=name,
        email=email,
        scheduled_at=scheduled_at,
        zoom_url=zoom_url,
        bq_summary=bq_summary,
        assignee=assignee,
        insights=insights,
    )
    logger.info("飞书访谈公告已发送")
