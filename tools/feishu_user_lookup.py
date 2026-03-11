"""
飞书表格兜底查询：当 Calendly 邮箱在 BigQuery 找不到对应用户时，
从指定飞书表格（用户名单）里按姓名匹配，取出对应的系统邮箱。

表格地址：https://pf6xrzskv9.feishu.cn/wiki/IoyXwcVKei8cfOkohh7czjXlnNe?sheet=77eddd
"""
import logging
from typing import Optional

import httpx

import config

logger = logging.getLogger(__name__)

# 表格配置（从 URL 解析）
SPREADSHEET_TOKEN = "IoyXwcVKei8cfOkohh7czjXlnNe"
SHEET_ID = "77eddd"

FEISHU_BASE_URL = "https://open.feishu.cn/open-apis"

# 缓存（避免每次触发都调 API）
_cache: dict[str, str] = {}  # name → email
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
    """从飞书表格读取全部数据，返回 name→email 映射。"""
    global _cache, _cache_loaded
    if _cache_loaded:
        return _cache

    try:
        token = _get_tenant_token()
        headers = {"Authorization": f"Bearer {token}"}

        # 先获取表格信息（用 range API 读取所有数据）
        resp = httpx.get(
            f"{FEISHU_BASE_URL}/sheets/v2/spreadsheets/{SPREADSHEET_TOKEN}/values/{SHEET_ID}",
            headers=headers,
            timeout=15,
        )
        if resp.status_code != 200:
            logger.warning(f"飞书表格读取失败: {resp.status_code} {resp.text[:200]}")
            return {}

        data = resp.json()
        rows = data.get("data", {}).get("valueRange", {}).get("values", [])
        if not rows:
            logger.warning("飞书表格为空或无法解析")
            return {}

        mapping: dict[str, str] = {}
        # 跳过表头，遍历每行
        # 假设格式：第一列=姓名，第二列（或某列）=邮箱
        # 需要先探测表头来确定列索引
        header = [str(c).strip().lower() if c else "" for c in rows[0]]
        name_col = next((i for i, h in enumerate(header) if "name" in h or "姓名" in h or "名字" in h), 0)
        email_col = next((i for i, h in enumerate(header) if "email" in h or "邮箱" in h or "mail" in h), 1)

        logger.info(f"飞书用户名单表头: {header[:5]}, 姓名列={name_col}, 邮箱列={email_col}")

        for row in rows[1:]:
            if len(row) <= max(name_col, email_col):
                continue
            name = str(row[name_col]).strip() if row[name_col] else ""
            email = str(row[email_col]).strip() if row[email_col] else ""
            if name and email and "@" in email:
                mapping[name.lower()] = email
                mapping[name] = email  # 保留原始大小写

        logger.info(f"飞书用户名单加载完成，共 {len(mapping) // 2} 条记录")
        _cache = mapping
        _cache_loaded = True
        return mapping

    except Exception as exc:
        logger.error(f"加载飞书用户名单失败: {exc}")
        return {}


def lookup_email_by_name(name: str) -> Optional[str]:
    """
    按用户姓名在飞书表格中查找系统邮箱。
    支持模糊匹配（包含关系）。
    """
    table = _load_user_table()
    if not table:
        return None

    # 精确匹配（不区分大小写）
    key = name.lower().strip()
    if key in table:
        return table[key]

    # 包含匹配
    for stored_name, email in table.items():
        if key in stored_name.lower() or stored_name.lower() in key:
            logger.info(f"姓名模糊匹配: '{name}' → '{stored_name}' → {email}")
            return email

    logger.warning(f"飞书用户名单中未找到: '{name}'")
    return None


def invalidate_cache() -> None:
    """手动清除缓存（需要重新加载表格时调用）。"""
    global _cache, _cache_loaded
    _cache = {}
    _cache_loaded = False
