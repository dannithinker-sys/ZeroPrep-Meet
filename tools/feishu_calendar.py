"""
飞书日历工具：为每次用户访谈自动创建日历事件并邀请参与人。
"""
import logging
from datetime import datetime, timezone, timedelta

import httpx

from tools.feishu_sender import _auth_headers

logger = logging.getLogger(__name__)

FEISHU_BASE_URL = "https://open.feishu.cn/open-apis"
CALENDAR_ID = "feishu.cn_zEtonNlfkJwRE0MQ4mYdBh@group.calendar.feishu.cn"

# 丹妮的 open_id（默认始终被邀请）
DANNI_OPEN_ID = "ou_9fa96a52cf7443bfaece184f72f322c0"


def create_interview_event(
    user_name: str,
    scheduled_at_iso: str,
    zoom_url: str,
    bq_summary: str,
    assignee: dict | None,
) -> str | None:
    """
    创建飞书日历事件，邀请丹妮 + 本次负责人。
    返回 event_id，失败返回 None。

    scheduled_at_iso: ISO 8601 格式，如 '2026-03-15T10:00:00Z'
    """
    try:
        # 解析时间，设定 1 小时访谈时长
        start_dt = datetime.fromisoformat(scheduled_at_iso.replace("Z", "+00:00"))
        end_dt = start_dt + timedelta(hours=1)
        start_ts = str(int(start_dt.timestamp()))
        end_ts = str(int(end_dt.timestamp()))

        desc_lines = [
            f"📋 用户：{user_name}",
            "",
            bq_summary,
        ]
        if zoom_url:
            desc_lines += ["", f"🔗 Zoom 链接：{zoom_url}"]
        desc_lines += ["", "⚡ 数据由光义 Claude Code Skills 驱动，由丹妮调教"]

        event_body = {
            "summary": f"用户访谈：{user_name}",
            "description": "\n".join(desc_lines),
            "start_time": {"timestamp": start_ts, "timezone": "Asia/Shanghai"},
            "end_time":   {"timestamp": end_ts,   "timezone": "Asia/Shanghai"},
            "free_busy_status": "busy",
            "attendee_ability": "can_see_others",
        }
        if zoom_url:
            event_body["location"] = {"name": "Zoom 会议", "address": zoom_url}

        resp = httpx.post(
            f"{FEISHU_BASE_URL}/calendar/v4/calendars/{CALENDAR_ID}/events",
            headers=_auth_headers(),
            json=event_body,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            logger.error(f"创建日历事件失败: {data}")
            return None

        event_id = data["data"]["event"]["event_id"]
        logger.info(f"日历事件已创建: {event_id}")

        # 邀请参与人：丹妮 + 负责人（去重）
        attendee_ids = {DANNI_OPEN_ID}
        if assignee and assignee.get("open_id"):
            attendee_ids.add(assignee["open_id"])

        attendees = [
            {"type": "user", "user_id": oid}
            for oid in attendee_ids
        ]
        att_resp = httpx.post(
            f"{FEISHU_BASE_URL}/calendar/v4/calendars/{CALENDAR_ID}/events/{event_id}/attendees",
            headers=_auth_headers(),
            json={"attendees": attendees, "need_notification": True},
            timeout=10,
        )
        att_resp.raise_for_status()
        att_data = att_resp.json()
        if att_data.get("code") != 0:
            logger.error(f"邀请参与人失败: {att_data}")
        else:
            names = ["丹妮"] + ([assignee["name"]] if assignee and assignee.get("name") else [])
            logger.info(f"已邀请参与人：{', '.join(set(names))}")

        return event_id

    except Exception as exc:
        logger.error(f"创建日历事件异常: {exc}")
        return None
