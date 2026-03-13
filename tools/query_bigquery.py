"""
BigQuery user profile query tool.
Loads SQL from sql_templates/user_profile.sql, injects configuration, and executes.
Customize the SQL template for your own database schema.
"""
import logging
import os
from pathlib import Path
from typing import Any

from google.cloud import bigquery
from google.oauth2 import service_account

import config

logger = logging.getLogger(__name__)

_SQL_TEMPLATE_PATH = Path(__file__).parent.parent / "sql_templates" / "user_profile.sql"


def _load_sql_template() -> str:
    """Reads the SQL template and substitutes project/dataset placeholders from config."""
    sql = _SQL_TEMPLATE_PATH.read_text(encoding="utf-8")
    sql = sql.replace("{bq_project}", config.BIGQUERY_PROJECT_ID)
    sql = sql.replace("{mysql_dataset}", config.BQ_MYSQL_DATASET)
    sql = sql.replace("{firebase_project}", config.FIREBASE_PROJECT_ID)
    sql = sql.replace("{firebase_dataset}", config.FIREBASE_DATASET)
    return sql


def _get_client() -> bigquery.Client:
    project = config.BIGQUERY_PROJECT_ID

    if config.BQ_CREDENTIALS_JSON:
        import json as _json
        creds_info = _json.loads(config.BQ_CREDENTIALS_JSON)
        credentials = service_account.Credentials.from_service_account_info(creds_info)
        return bigquery.Client(project=project, credentials=credentials)

    creds_path = config.BQ_CREDENTIALS_PATH
    if creds_path and os.path.exists(creds_path):
        credentials = service_account.Credentials.from_service_account_file(creds_path)
        return bigquery.Client(project=project, credentials=credentials)

    raise RuntimeError(
        "BigQuery credentials not found. "
        "Set BQ_CREDENTIALS_JSON (cloud) or BQ_CREDENTIALS_PATH (local)."
    )


def fetch_user_profile(email: str) -> dict[str, Any]:
    """
    Fetches behavioral profile for a user by email from BigQuery.
    Returns a dict of field→value pairs.
    Returns {"_not_found": True} if no matching user is found.
    """
    try:
        from tools.event_definitions import EVENT_DEFINITIONS
        client = _get_client()

        defined_events_list = ", ".join(f"'{k}'" for k in EVENT_DEFINITIONS.keys())
        sql = _load_sql_template().replace("{defined_events}", defined_events_list)

        job_config = bigquery.QueryJobConfig(
            query_parameters=[
                bigquery.ScalarQueryParameter("user_email", "STRING", email),
            ]
        )
        results = client.query(sql, job_config=job_config).result()
        rows = list(results)
        if not rows:
            logger.warning(f"No user found in BigQuery for email: {email}")
            return {"_not_found": True}

        return dict(rows[0].items())

    except Exception as exc:
        logger.error(f"BigQuery query failed: {exc}", exc_info=True)
        return {"_error": str(exc)}


def run_custom_sql(sql: str) -> list[dict[str, Any]]:
    """
    Executes arbitrary SQL and returns a list of row dicts.
    Used by the Feishu @mention Q&A feature (Claude tool_use).
    """
    try:
        client = _get_client()
        results = client.query(sql).result()
        return [dict(row.items()) for row in results]
    except Exception as exc:
        logger.error(f"Custom BigQuery query failed: {exc}", exc_info=True)
        raise


def format_user_profile_for_card(data: dict[str, Any]) -> str:
    """Formats BigQuery user data into a Feishu card display string."""
    if data.get("_not_found"):
        return "⚠️ User not found in the database. May be a new user or email mismatch."
    if data.get("_error"):
        return f"⚠️ Data query failed: {data['_error']}"

    sub_status = data.get("subscription_status") or "None"
    has_subscription = sub_status not in ("None", None, "")

    paid_count = data.get("paid_count", 0)
    revenue = data.get("revenue_usd", 0)
    has_orders = paid_count and paid_count > 0

    sessions = data.get("sessions_last_30", 0)
    total_events = data.get("total_events_last_30", 0)
    avg_events = round(total_events / sessions) if sessions else 0

    lines = [
        f"• Registered: {data.get('registered_at', 'N/A')} | Source: {data.get('signup_source') or 'N/A'} | Country: {data.get('country', 'N/A')}",
    ]

    if has_subscription:
        sub_type = data.get("subscription_type") or ""
        sub_period = data.get("subscription_period_months")
        period_label = f" ({sub_period}mo)" if sub_period else ""
        channel = data.get("subscription_channel") or ""
        is_trial = data.get("is_trial", "No")
        cancel = data.get("cancel_status", "")
        lines.append(
            f"• Subscription: {sub_status} — {sub_type}{period_label} ({channel})"
            f"{'｜Trial' if is_trial == 'Yes' else ''}{'｜' + cancel if cancel == 'Cancelled' else ''}"
        )
        lines.append(
            f"  {data.get('subscription_start', '')} → {data.get('subscription_expire', '')}"
        )
    else:
        lines.append("• Subscription: None")

    if has_orders:
        lines.append(
            f"• Paid orders: {paid_count} | Revenue: ${revenue:.2f}"
            f" | First: {data.get('first_order', 'N/A')}"
        )
    else:
        lines.append("• Paid orders: 0 (never paid)")

    lines.append(
        f"• Active days — last 7d: {data.get('active_days_last_7', 0)} | last 30d: {data.get('active_days_last_30', 0)}"
    )
    lines.append(
        f"• Sessions (30d): {sessions} | Total events: {total_events}"
        + (f" (avg {avg_events}/session)" if sessions and avg_events else "")
    )

    top_str = data.get("top_features", "")
    if top_str:
        from tools.event_definitions import enrich_top_features
        enriched = enrich_top_features(top_str)
        if enriched:
            lines.append("• Top feature usage:")
            for scene, evt, desc, cnt in enriched:
                lines.append(f"　　▸ {scene}: {desc} ({cnt}x)")

    return "\n".join(lines)
