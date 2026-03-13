"""
Feishu Calendar tool: automatically creates a calendar event for each user interview
and invites the assigned team members.
"""
import logging
from datetime import datetime, timezone, timedelta

import httpx

import config
from tools.feishu_sender import _auth_headers

logger = logging.getLogger(__name__)

FEISHU_BASE_URL = "https://open.feishu.cn/open-apis"


def create_interview_event(
    user_name: str,
    scheduled_at_iso: str,
    zoom_url: str,
    bq_summary: str,
    assignee: dict | None,
) -> str | None:
    """
    Creates a Feishu calendar event and invites the default attendee + assigned interviewer.
    Returns event_id on success, None on failure.

    scheduled_at_iso: ISO 8601 string, e.g. '2026-03-15T10:00:00Z'
    """
    calendar_id = config.FEISHU_CALENDAR_ID
    if not calendar_id:
        logger.warning("FEISHU_CALENDAR_ID not set, skipping calendar event creation")
        return None

    try:
        start_dt = datetime.fromisoformat(scheduled_at_iso.replace("Z", "+00:00"))
        end_dt = start_dt + timedelta(hours=1)
        start_ts = str(int(start_dt.timestamp()))
        end_ts = str(int(end_dt.timestamp()))

        desc_lines = [
            f"📋 User: {user_name}",
            "",
            bq_summary,
        ]
        if zoom_url:
            desc_lines += ["", f"🔗 Meeting link: {zoom_url}"]
        desc_lines += ["", f"⚡ Powered by {config.BOT_NAME}"]

        event_body = {
            "summary": f"User Interview: {user_name}",
            "description": "\n".join(desc_lines),
            "start_time": {"timestamp": start_ts, "timezone": "Asia/Shanghai"},
            "end_time":   {"timestamp": end_ts,   "timezone": "Asia/Shanghai"},
            "free_busy_status": "busy",
            "attendee_ability": "can_see_others",
        }
        if zoom_url:
            event_body["location"] = {"name": "Video Meeting", "address": zoom_url}

        resp = httpx.post(
            f"{FEISHU_BASE_URL}/calendar/v4/calendars/{calendar_id}/events",
            headers=_auth_headers(),
            json=event_body,
            timeout=10,
        )
        resp.raise_for_status()
        data = resp.json()
        if data.get("code") != 0:
            logger.error(f"Failed to create calendar event: {data}")
            return None

        event_id = data["data"]["event"]["event_id"]
        logger.info(f"Calendar event created: {event_id}")

        # Invite default attendee + assignee (deduplicated)
        attendee_ids: set[str] = set()
        if config.FEISHU_DEFAULT_ATTENDEE_OPEN_ID:
            attendee_ids.add(config.FEISHU_DEFAULT_ATTENDEE_OPEN_ID)
        if assignee and assignee.get("open_id"):
            attendee_ids.add(assignee["open_id"])

        if not attendee_ids:
            logger.info("No attendees configured, skipping invite")
            return event_id

        attendees = [{"type": "user", "user_id": oid} for oid in attendee_ids]
        att_resp = httpx.post(
            f"{FEISHU_BASE_URL}/calendar/v4/calendars/{calendar_id}/events/{event_id}/attendees",
            headers=_auth_headers(),
            json={"attendees": attendees, "need_notification": True},
            timeout=10,
        )
        att_resp.raise_for_status()
        att_data = att_resp.json()
        if att_data.get("code") != 0:
            logger.error(f"Failed to invite attendees: {att_data}")
        else:
            names = []
            if config.FEISHU_DEFAULT_ATTENDEE_OPEN_ID:
                names.append(config.FEISHU_DEFAULT_ATTENDEE_NAME)
            if assignee and assignee.get("name"):
                names.append(assignee["name"])
            logger.info(f"Invited attendees: {', '.join(set(names))}")

        return event_id

    except Exception as exc:
        logger.error(f"Error creating calendar event: {exc}")
        return None
