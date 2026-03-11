"""
BigQuery 用户行为数据查询工具。
复用 AIO_DS Skill 的 query_bigquery 能力，按用户邮箱拉取预设指标。
"""
import logging
import os
from typing import Any

from google.cloud import bigquery
from google.oauth2 import service_account

import config

logger = logging.getLogger(__name__)

# ── 预设查询：用邮箱匹配 AIO 用户，返回访谈前需要了解的核心行为指标 ──────────────
# 表结构来源：AIO DA skills/query_bigquery/templates/table_schemas.md
#
# 关键 ID 映射：
#   userInfo.deviceId = subscription.deviceId = orderWeb.deviceId = events.user_id
#   AIO 订单特征：orderWeb.source LIKE 'aio-%'
USER_PROFILE_QUERY = """
WITH user_base AS (
  -- 用邮箱找用户基础信息
  SELECT
    deviceId,
    email,
    userName,
    country,
    system AS platform,
    createTime AS registered_at,
    source AS signup_source,
    isAnonymous
  FROM `biblia-sagrada-consigo.solvely_mysql_migration.userInfo`
  WHERE LOWER(email) = LOWER(@user_email)
    AND (isAnonymous = 0 OR isAnonymous IS NULL)
  LIMIT 1
),
subscription_info AS (
  -- 订阅状态（当前快照）；SAFE.TIMESTAMP_SECONDS 可容忍 0 或越界值
  SELECT
    s.deviceId,
    s.productId,
    s.period,
    s.expired,
    s.isCancel,
    s.refund,
    s.regular,
    s.isTrialPeriod,
    s.subscriptionType,
    SAFE.TIMESTAMP_SECONDS(s.purchaseTimeStamp) AS purchase_time,
    SAFE.TIMESTAMP_SECONDS(s.expireTimeStamp) AS expire_time,
    s.bundleId
  FROM user_base u
  JOIN `biblia-sagrada-consigo.solvely_mysql_migration.subscription` s
    ON u.deviceId = s.deviceId
  WHERE s.purchaseTimeStamp BETWEEN 1 AND 253402300799
),
aio_orders AS (
  -- AIO 相关订单（source LIKE 'aio-%'）
  SELECT
    COUNT(*) AS aio_order_count,
    SUM(CASE WHEN status = 'complete' AND refund = 0 THEN 1 ELSE 0 END) AS aio_paid_count,
    SUM(CASE WHEN status = 'complete' AND refund = 0 THEN amount ELSE 0 END) / 100.0 AS aio_total_revenue_usd,
    MIN(createTime) AS first_aio_order_time,
    MAX(createTime) AS last_aio_order_time
  FROM user_base u
  JOIN `biblia-sagrada-consigo.solvely_mysql_migration.orderWeb` o
    ON u.deviceId = o.deviceId
  WHERE LOWER(o.source) LIKE 'aio-%'
),
firebase_raw AS (
  -- 近 30 日 Firebase 日志，只扫一次（web_activity + top_features 共用）
  SELECT
    event_name,
    event_timestamp,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id
  FROM user_base u
  JOIN `solvely-a3b82.analytics_365900100.events_intraday_*` e
    ON u.deviceId = e.user_id
  WHERE _TABLE_SUFFIX BETWEEN
    FORMAT_DATE('%Y%m%d', DATE_SUB(CURRENT_DATE(), INTERVAL 29 DAY))
    AND FORMAT_DATE('%Y%m%d', CURRENT_DATE())
),
web_activity AS (
  SELECT
    COUNT(DISTINCT DATE(TIMESTAMP_MICROS(event_timestamp))) AS active_days_last_30,
    COUNT(DISTINCT CASE
      WHEN DATE(TIMESTAMP_MICROS(event_timestamp)) > DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
      THEN DATE(TIMESTAMP_MICROS(event_timestamp)) END) AS active_days_last_7,
    COUNT(*) AS total_events_last_30,
    COUNT(DISTINCT CASE WHEN event_name = 'session_start' THEN ga_session_id END) AS sessions_last_30
  FROM firebase_raw
),
top_features AS (
  -- 只统计 AIO 埋点定义中有记录的自定义事件，去掉系统噪声，取 TOP 20 供后续 Python 去重
  SELECT STRING_AGG(event_name || '×' || CAST(cnt AS STRING) ORDER BY cnt DESC) AS top_events_str
  FROM (
    SELECT event_name, COUNT(*) AS cnt
    FROM firebase_raw
    WHERE event_name IN (__DEFINED_EVENTS__)
    GROUP BY event_name
    ORDER BY cnt DESC
    LIMIT 20
  )
)
SELECT
  -- 用户基础
  ub.deviceId AS user_id,
  ub.email,
  ub.userName AS name,
  ub.country,
  ub.platform,
  ub.signup_source,
  -- userInfo.createTime 是 DATETIME 类型，用 FORMAT_DATETIME
  FORMAT_DATETIME('%Y-%m-%d', ub.registered_at) AS registered_at,

  -- 订阅状态
  si.productId,
  si.period AS subscription_period_months,
  CASE si.subscriptionType WHEN 1 THEN 'Solver' WHEN 2 THEN 'Writer' WHEN 3 THEN 'Solver+Writer' ELSE 'Unknown' END AS subscription_type,
  CASE si.expired WHEN 0 THEN '有效' WHEN 1 THEN '已过期' ELSE '无' END AS subscription_status,
  CASE si.isTrialPeriod WHEN 1 THEN '是' ELSE '否' END AS is_trial,
  CASE si.isCancel WHEN 1 THEN '已取消' ELSE '未取消' END AS cancel_status,
  FORMAT_TIMESTAMP('%Y-%m-%d', si.purchase_time) AS subscription_start,
  FORMAT_TIMESTAMP('%Y-%m-%d', si.expire_time) AS subscription_expire,
  CASE WHEN si.bundleId = 'stripe' THEN 'Web' ELSE 'iOS' END AS subscription_channel,

  -- AIO 订单（orderWeb.createTime 也是 DATETIME）
  COALESCE(ao.aio_order_count, 0) AS aio_order_count,
  COALESCE(ao.aio_paid_count, 0) AS aio_paid_count,
  COALESCE(ao.aio_total_revenue_usd, 0) AS aio_revenue_usd,
  FORMAT_DATETIME('%Y-%m-%d', ao.first_aio_order_time) AS first_aio_order,
  FORMAT_DATETIME('%Y-%m-%d', ao.last_aio_order_time) AS last_aio_order,

  -- 近期活跃度
  COALESCE(wa.active_days_last_7, 0) AS active_days_last_7,
  COALESCE(wa.active_days_last_30, 0) AS active_days_last_30,
  COALESCE(wa.total_events_last_30, 0) AS total_events_last_30,
  COALESCE(wa.sessions_last_30, 0) AS sessions_last_30,

  -- 近 30 日 Top 5 高频功能
  COALESCE(tf.top_events_str, '') AS top_features

FROM user_base ub
LEFT JOIN subscription_info si USING (deviceId)
LEFT JOIN aio_orders ao ON TRUE
LEFT JOIN web_activity wa ON TRUE
LEFT JOIN top_features tf ON TRUE
"""


def _get_client() -> bigquery.Client:
    project = config.BIGQUERY_PROJECT_ID

    # 优先用环境变量中的 JSON 字符串（Render 等云部署）
    if config.BQ_CREDENTIALS_JSON:
        import json as _json
        creds_info = _json.loads(config.BQ_CREDENTIALS_JSON)
        credentials = service_account.Credentials.from_service_account_info(creds_info)
        return bigquery.Client(project=project, credentials=credentials)

    # 其次用本地文件路径（本地开发）
    creds_path = config.BQ_CREDENTIALS_PATH
    if creds_path and os.path.exists(creds_path):
        credentials = service_account.Credentials.from_service_account_file(creds_path)
        return bigquery.Client(project=project, credentials=credentials)

    raise RuntimeError(f"未找到 BQ 凭证：请设置 BQ_CREDENTIALS_JSON 或 BQ_CREDENTIALS_PATH")


def fetch_user_profile(email: str) -> dict[str, Any]:
    """
    用邮箱从 BigQuery 拉取该用户的行为数据。
    返回字典，键为字段名，值为数据值。
    找不到用户时返回 {"_not_found": True}。
    """
    try:
        from tools.event_definitions import AIO_EVENT_DEFINITIONS
        client = _get_client()
        # 把埋点定义 key 列表注入 SQL，让 BQ 在聚合阶段就只保留有意义的事件
        defined_events_list = ", ".join(f"'{k}'" for k in AIO_EVENT_DEFINITIONS.keys())
        sql = USER_PROFILE_QUERY.replace("__DEFINED_EVENTS__", defined_events_list)

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("user_email", "STRING", email),
            ]
        )
        results = client.query(sql, job_config=job_config).result()
        rows = list(results)
        if not rows:
            logger.warning(f"BigQuery: 未找到邮箱为 {email} 的用户")
            return {"_not_found": True}

        row = rows[0]
        return dict(row.items())

    except Exception as exc:
        logger.error(f"BigQuery 查询失败: {exc}", exc_info=True)
        return {"_error": str(exc)}


def run_custom_sql(sql: str) -> list[dict[str, Any]]:
    """
    执行自定义 SQL，返回行列表。供飞书机器人 @mention 交互时使用。
    """
    try:
        client = _get_client()
        results = client.query(sql).result()
        return [dict(row.items()) for row in results]
    except Exception as exc:
        logger.error(f"BigQuery 自定义查询失败: {exc}", exc_info=True)
        raise


def format_user_profile_for_card(data: dict[str, Any]) -> str:
    """将 BigQuery 返回的用户数据格式化为飞书卡片展示文本。"""
    if data.get("_not_found"):
        return "⚠️ 暂未在 BigQuery 中找到该用户，可能是新用户或邮箱不匹配。"
    if data.get("_error"):
        return f"⚠️ 数据查询失败：{data['_error']}"

    sub_status = data.get("subscription_status") or "无"
    has_subscription = sub_status not in ("无", None, "")

    aio_paid = data.get("aio_paid_count", 0)
    aio_rev = data.get("aio_revenue_usd", 0)
    has_aio = aio_paid and aio_paid > 0

    sessions = data.get("sessions_last_30", 0)
    total_events = data.get("total_events_last_30", 0)
    avg_events = round(total_events / sessions) if sessions else 0

    lines = [
        f"• 注册：{data.get('registered_at', 'N/A')} | 来源：{data.get('signup_source') or 'N/A'} | 国家：{data.get('country', 'N/A')}",
    ]

    # 订阅：有订阅才展示
    if has_subscription:
        sub_type = data.get("subscription_type") or ""
        sub_period = data.get("subscription_period_months")
        period_label = f"（{sub_period}个月）" if sub_period else ""
        channel = data.get("subscription_channel") or ""
        is_trial = data.get("is_trial", "否")
        cancel = data.get("cancel_status", "")
        lines.append(
            f"• 订阅：{sub_status} — {sub_type}{period_label}（{channel}）"
            f"{'｜试用中' if is_trial == '是' else ''}{'｜' + cancel if cancel == '已取消' else ''}"
        )
        lines.append(
            f"  {data.get('subscription_start', '')} → {data.get('subscription_expire', '')}"
        )
    else:
        lines.append("• 订阅：无")

    # AIO 付费：有才展示
    if has_aio:
        lines.append(
            f"• AIO 付费：{aio_paid} 次 | 金额：${aio_rev:.2f}"
            f" | 首单：{data.get('first_aio_order', 'N/A')}"
        )
    else:
        lines.append("• AIO 付费：0 次（从未付费）")

    # 活跃度
    lines.append(
        f"• 近 7 日活跃：{data.get('active_days_last_7', 0)} 天 | 近 30 日：{data.get('active_days_last_30', 0)} 天"
    )
    lines.append(
        f"• 近 30 日 Sessions：{sessions} 次 | 总事件：{total_events}"
        + (f"（均 {avg_events} 事件/次）" if sessions and avg_events else "")
    )

    # Top features：按场景去重，展示"场景名（代表事件名，N次）"
    top_str = data.get("top_features", "")
    if top_str:
        from tools.event_definitions import enrich_top_features
        enriched = enrich_top_features(top_str)
        if enriched:
            # (scene_label, repr_event, desc, total_count)
            parts = [
                f"{scene}：{desc}（{cnt}次）"
                for scene, evt, desc, cnt in enriched
            ]
            lines.append("• 高频功能场景：\n  " + "\n  ".join(parts))

    return "\n".join(lines)
