"""
飞书消息发送工具。
支持：
  1. 群发 / 私信（DM）富文本交互卡片（访谈公告）
  2. 发送普通文本消息（机器人 @mention 回复）
"""
import json
import logging
import time
from typing import Any

import httpx

import config

logger = logging.getLogger(__name__)

FEISHU_BASE_URL = "https://open.feishu.cn/open-apis"

# ── Token 缓存 ────────────────────────────────────────────────────────────────
_token_cache: dict[str, Any] = {"token": None, "expires_at": 0}


def _get_tenant_token() -> str:
    now = time.time()
    if _token_cache["token"] and now < _token_cache["expires_at"] - 60:
        return _token_cache["token"]

    resp = httpx.post(
        f"{FEISHU_BASE_URL}/auth/v3/tenant_access_token/internal",
        json={"app_id": config.FEISHU_APP_ID, "app_secret": config.FEISHU_APP_SECRET},
        timeout=10,
    )
    resp.raise_for_status()
    data = resp.json()
    if data.get("code") != 0:
        raise RuntimeError(f"获取飞书 token 失败: {data}")

    _token_cache["token"] = data["tenant_access_token"]
    _token_cache["expires_at"] = now + data.get("expire", 7200)
    return _token_cache["token"]


def _auth_headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {_get_tenant_token()}",
        "Content-Type": "application/json",
    }


# ── 构建访谈公告卡片 ───────────────────────────────────────────────────────────

def _build_interview_card(
    name: str,
    email: str,
    scheduled_at: str,
    zoom_url: str,
    bq_summary: str,
    assignee: dict | None,
    insights: list[str],
    questions: list[str],
    is_test: bool = False,
) -> dict:
    """构建飞书交互卡片 JSON。"""

    test_badge = "【测试】" if is_test else ""

    # @mention 文本
    if assignee:
        mention_text = f'<at id="{assignee["open_id"]}"></at> 这个用户归你负责！'
    else:
        mention_text = "（未设置受访者名单，请在 INTERVIEWERS 配置中添加）"

    # 数据洞察区块
    if insights:
        insight_lines = "\n".join(f"• {s}" for s in insights)
        insights_block = {
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"**🔍 数据洞察**\n{insight_lines}"},
        }
    else:
        insights_block = None

    # 建议访谈问题区块
    if questions:
        q_lines = "\n".join(f"{i+1}. {q}" for i, q in enumerate(questions))
        questions_block = {
            "tag": "div",
            "text": {"tag": "lark_md", "content": f"**💡 建议访谈问题**\n{q_lines}"},
        }
    else:
        questions_block = None

    elements = [
        # 标题
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"**📅 {test_badge}新用户访谈已预约**",
            },
        },
        {"tag": "hr"},
        # 基本信息
        {
            "tag": "div",
            "fields": [
                {
                    "is_short": True,
                    "text": {"tag": "lark_md", "content": f"**👤 用户**\n{name}"},
                },
                {
                    "is_short": True,
                    "text": {"tag": "lark_md", "content": f"**📧 邮箱**\n{email}"},
                },
            ],
        },
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": (
                    f"**🕐 访谈时间**\n{scheduled_at}"
                    + (f"\n**🔗 Zoom 链接**\n[点击加入会议]({zoom_url})" if zoom_url else "")
                ),
            },
        },
        {"tag": "hr"},
        # 用户行为数据
        {
            "tag": "div",
            "text": {
                "tag": "lark_md",
                "content": f"**📊 用户行为数据**\n{bq_summary}",
            },
        },
    ]

    # 插入数据洞察
    if insights_block:
        elements.append({"tag": "hr"})
        elements.append(insights_block)

    # 插入建议问题
    if questions_block:
        elements.append({"tag": "hr"})
        elements.append(questions_block)

    # 负责人 @mention
    elements.append({"tag": "hr"})
    elements.append({
        "tag": "div",
        "text": {"tag": "lark_md", "content": f"**🎯 本次负责人**\n{mention_text}"},
    })
    elements.append({
        "tag": "div",
        "text": {
            "tag": "lark_md",
            "content": "_💬 @机器人 可追问关于此用户的任何问题，支持 AIO\\_DS 深度数据分析_",
        },
    })

    return {
        "schema": "2.0",
        "config": {"wide_screen_mode": True},
        "body": {"elements": elements},
    }


# ── 发送访谈公告（群或私信）─────────────────────────────────────────────────────

def send_interview_card(
    name: str,
    email: str,
    scheduled_at: str,
    bq_summary: str,
    zoom_url: str = "",
    assignee: dict | None = None,
    insights: list[str] | None = None,
    questions: list[str] | None = None,
    chat_id: str | None = None,
) -> dict:
    """
    发送访谈公告卡片。
    TEST_MODE=true 时发私信给 TEST_USER_OPEN_ID，否则发群消息。
    """
    is_test = config.TEST_MODE
    card = _build_interview_card(
        name=name,
        email=email,
        scheduled_at=scheduled_at,
        zoom_url=zoom_url,
        bq_summary=bq_summary,
        assignee=assignee,
        insights=insights or [],
        questions=questions or [],
        is_test=is_test,
    )

    if is_test and config.TEST_USER_OPEN_ID:
        # 私信模式
        receive_id = config.TEST_USER_OPEN_ID
        receive_id_type = "open_id"
        logger.info(f"[测试模式] 发私信到 {receive_id}")
    else:
        # 群消息模式
        receive_id = chat_id or config.FEISHU_GROUP_CHAT_ID
        receive_id_type = "chat_id"

    payload = {
        "receive_id": receive_id,
        "msg_type": "interactive",
        "content": json.dumps(card),
    }

    resp = httpx.post(
        f"{FEISHU_BASE_URL}/im/v1/messages",
        params={"receive_id_type": receive_id_type},
        headers=_auth_headers(),
        json=payload,
        timeout=15,
    )
    resp.raise_for_status()
    result = resp.json()
    if result.get("code") != 0:
        logger.error(f"发送飞书卡片失败: {result}")
    else:
        mode = "私信[测试]" if is_test else f"群 {receive_id}"
        logger.info(f"访谈公告卡片已发送至 {mode}")
    return result


# ── 发送普通文本消息（@mention 回复）────────────────────────────────────────────

def send_text_message(
    chat_id: str,
    text: str,
    reply_message_id: str | None = None,
) -> dict:
    if reply_message_id:
        resp = httpx.post(
            f"{FEISHU_BASE_URL}/im/v1/messages/{reply_message_id}/reply",
            headers=_auth_headers(),
            json={"msg_type": "text", "content": json.dumps({"text": text})},
            timeout=15,
        )
    else:
        resp = httpx.post(
            f"{FEISHU_BASE_URL}/im/v1/messages",
            params={"receive_id_type": "chat_id"},
            headers=_auth_headers(),
            json={
                "receive_id": chat_id,
                "msg_type": "text",
                "content": json.dumps({"text": text}),
            },
            timeout=15,
        )

    resp.raise_for_status()
    result = resp.json()
    if result.get("code") != 0:
        logger.error(f"发送文本消息失败: {result}")
    return result
