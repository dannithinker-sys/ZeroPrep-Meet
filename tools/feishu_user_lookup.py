"""
Feishu Spreadsheet fallback lookup: when a Calendly invitee's email is not found
in the database, attempt to resolve their system email by name from a Feishu sheet.

Configure via environment variables:
  FEISHU_FALLBACK_SPREADSHEET_TOKEN  — token from the spreadsheet URL
  FEISHU_FALLBACK_SHEET_ID           — sheet tab ID

Expected sheet columns (auto-detected by header name):
  - A column containing "name" / "姓名" / "名字"
  - A column containing "email" / "邮箱" / "mail"
"""
import logging
from typing import Optional

import httpx

import config

logger = logging.getLogger(__name__)

FEISHU_BASE_URL = "https://open.feishu.cn/open-apis"

_cache: dict[str, str] = {}
_cache_loaded = False


def _get_tenant_token() -> str:
    resp = httpx.post(
        f"{FEISHU_BASE_URL}/auth/v3/tenant_access_token/internal",
        json={"app_id": config.FEISHU_APP_ID, "app_secret": config.FEISHU_APP_SECRET},
        timeout=10,
    )
    resp.raise_for_status()
    return resp.json()["tenant_access_token"]


def _load_user_table() -> dict[str, str]:
    """Reads the Feishu spreadsheet and returns a name→email mapping."""
    global _cache, _cache_loaded
    if _cache_loaded:
        return _cache

    spreadsheet_token = config.FEISHU_FALLBACK_SPREADSHEET_TOKEN
    sheet_id = config.FEISHU_FALLBACK_SHEET_ID

    if not spreadsheet_token or not sheet_id:
        logger.info("FEISHU_FALLBACK_SPREADSHEET_TOKEN or FEISHU_FALLBACK_SHEET_ID not set, skipping fallback lookup")
        return {}

    try:
        token = _get_tenant_token()
        headers = {"Authorization": f"Bearer {token}"}

        resp = httpx.get(
            f"{FEISHU_BASE_URL}/sheets/v2/spreadsheets/{spreadsheet_token}/values/{sheet_id}",
            headers=headers,
            timeout=15,
        )
        if resp.status_code != 200:
            logger.warning(f"Failed to read Feishu sheet: {resp.status_code} {resp.text[:200]}")
            return {}

        data = resp.json()
        rows = data.get("data", {}).get("valueRange", {}).get("values", [])
        if not rows:
            logger.warning("Feishu sheet is empty or could not be parsed")
            return {}

        mapping: dict[str, str] = {}
        header = [str(c).strip().lower() if c else "" for c in rows[0]]
        name_col = next((i for i, h in enumerate(header) if "name" in h or "姓名" in h or "名字" in h), 0)
        email_col = next((i for i, h in enumerate(header) if "email" in h or "邮箱" in h or "mail" in h), 1)

        logger.info(f"Sheet header: {header[:5]}, name_col={name_col}, email_col={email_col}")

        for row in rows[1:]:
            if len(row) <= max(name_col, email_col):
                continue
            name = str(row[name_col]).strip() if row[name_col] else ""
            email = str(row[email_col]).strip() if row[email_col] else ""
            if name and email and "@" in email:
                mapping[name.lower()] = email
                mapping[name] = email

        logger.info(f"Loaded {len(mapping) // 2} user records from Feishu sheet")
        _cache = mapping
        _cache_loaded = True
        return mapping

    except Exception as exc:
        logger.error(f"Failed to load Feishu user table: {exc}")
        return {}


def lookup_email_by_name(name: str) -> Optional[str]:
    """
    Looks up a system email by user name from the Feishu spreadsheet.
    Supports fuzzy (substring) matching.
    """
    table = _load_user_table()
    if not table:
        return None

    key = name.lower().strip()
    if key in table:
        return table[key]

    for stored_name, email in table.items():
        if key in stored_name.lower() or stored_name.lower() in key:
            logger.info(f"Fuzzy name match: '{name}' → '{stored_name}' → {email}")
            return email

    logger.warning(f"Name not found in Feishu sheet: '{name}'")
    return None


def invalidate_cache() -> None:
    """Clears the in-memory cache to force a fresh load on next call."""
    global _cache, _cache_loaded
    _cache = {}
    _cache_loaded = False
