-- ============================================================
-- ZeroPrep-Meet: User Profile Query Template
-- ============================================================
-- Customize this file for your own database schema.
--
-- Placeholders replaced at runtime by query_bigquery.py:
--   {bq_project}      → BIGQUERY_PROJECT_ID env var
--   {mysql_dataset}   → BQ_MYSQL_DATASET env var
--   {firebase_project}→ FIREBASE_PROJECT_ID env var
--   {firebase_dataset}→ FIREBASE_DATASET env var
--   {defined_events}  → auto-injected list from event_definitions.py
--
-- The query receives one parameter: @user_email (STRING)
-- It should return a single row with any columns you want shown
-- in the Feishu card and passed to the AI insight generator.
-- ============================================================

WITH user_base AS (
  -- Look up user by email from your user table
  SELECT
    deviceId,          -- your unique user identifier
    email,
    userName,
    country,
    system            AS platform,
    createTime        AS registered_at,
    source            AS signup_source
  FROM `{bq_project}.{mysql_dataset}.userInfo`
  WHERE LOWER(email) = LOWER(@user_email)
    AND (isAnonymous = 0 OR isAnonymous IS NULL)
  LIMIT 1
),

subscription_info AS (
  -- Current subscription snapshot
  SELECT
    s.deviceId,
    s.productId,
    s.period,
    s.expired,
    s.isCancel,
    s.isTrialPeriod,
    s.subscriptionType,
    SAFE.TIMESTAMP_SECONDS(s.purchaseTimeStamp) AS purchase_time,
    SAFE.TIMESTAMP_SECONDS(s.expireTimeStamp)   AS expire_time,
    s.bundleId
  FROM user_base u
  JOIN `{bq_project}.{mysql_dataset}.subscription` s ON u.deviceId = s.deviceId
  WHERE s.purchaseTimeStamp BETWEEN 1 AND 253402300799
),

orders AS (
  -- Paid orders for your product
  SELECT
    COUNT(*)                                                                   AS order_count,
    SUM(CASE WHEN status = 'complete' AND refund = 0 THEN 1    ELSE 0 END)    AS paid_count,
    SUM(CASE WHEN status = 'complete' AND refund = 0 THEN amount ELSE 0 END)
      / 100.0                                                                   AS total_revenue_usd,
    MIN(createTime) AS first_order_time,
    MAX(createTime) AS last_order_time
  FROM user_base u
  JOIN `{bq_project}.{mysql_dataset}.orderWeb` o ON u.deviceId = o.deviceId
  -- Add a WHERE clause here if you need to filter by product/source
),

firebase_raw AS (
  -- Last 30 days of Firebase/Analytics events for this user
  SELECT
    event_name,
    event_timestamp,
    (SELECT value.int_value FROM UNNEST(event_params) WHERE key = 'ga_session_id') AS ga_session_id
  FROM user_base u
  JOIN `{firebase_project}.{firebase_dataset}.events_intraday_*` e ON u.deviceId = e.user_id
  WHERE _TABLE_SUFFIX BETWEEN
    FORMAT_DATE('%Y%m%d', DATE_SUB(CURRENT_DATE(), INTERVAL 29 DAY))
    AND FORMAT_DATE('%Y%m%d', CURRENT_DATE())
),

web_activity AS (
  SELECT
    COUNT(DISTINCT DATE(TIMESTAMP_MICROS(event_timestamp)))                      AS active_days_last_30,
    COUNT(DISTINCT CASE
      WHEN DATE(TIMESTAMP_MICROS(event_timestamp)) > DATE_SUB(CURRENT_DATE(), INTERVAL 7 DAY)
      THEN DATE(TIMESTAMP_MICROS(event_timestamp)) END)                          AS active_days_last_7,
    COUNT(*)                                                                     AS total_events_last_30,
    COUNT(DISTINCT CASE WHEN event_name = 'session_start' THEN ga_session_id END) AS sessions_last_30
  FROM firebase_raw
),

top_features AS (
  -- Count only events defined in your EVENT_DEFINITIONS (injected at runtime)
  -- Filters out system noise. Returns top 20 for Python-side deduplication.
  SELECT STRING_AGG(event_name || '×' || CAST(cnt AS STRING) ORDER BY cnt DESC) AS top_events_str
  FROM (
    SELECT event_name, COUNT(*) AS cnt
    FROM firebase_raw
    WHERE event_name IN ({defined_events})
    GROUP BY event_name
    ORDER BY cnt DESC
    LIMIT 20
  )
)

SELECT
  -- User identity
  ub.deviceId      AS user_id,
  ub.email,
  ub.userName      AS name,
  ub.country,
  ub.platform,
  ub.signup_source,
  FORMAT_DATETIME('%Y-%m-%d', ub.registered_at) AS registered_at,

  -- Subscription
  si.productId,
  si.period        AS subscription_period_months,
  si.subscriptionType,
  CASE si.expired      WHEN 0 THEN 'Active' WHEN 1 THEN 'Expired' ELSE 'None' END AS subscription_status,
  CASE si.isTrialPeriod WHEN 1 THEN 'Yes'   ELSE 'No' END                         AS is_trial,
  CASE si.isCancel     WHEN 1 THEN 'Cancelled' ELSE 'Active' END                  AS cancel_status,
  FORMAT_TIMESTAMP('%Y-%m-%d', si.purchase_time) AS subscription_start,
  FORMAT_TIMESTAMP('%Y-%m-%d', si.expire_time)   AS subscription_expire,
  CASE WHEN si.bundleId = 'stripe' THEN 'Web' ELSE 'iOS' END AS subscription_channel,

  -- Orders
  COALESCE(o.order_count,        0) AS order_count,
  COALESCE(o.paid_count,         0) AS paid_count,
  COALESCE(o.total_revenue_usd,  0) AS revenue_usd,
  FORMAT_DATETIME('%Y-%m-%d', o.first_order_time) AS first_order,
  FORMAT_DATETIME('%Y-%m-%d', o.last_order_time)  AS last_order,

  -- Recent activity
  COALESCE(wa.active_days_last_7,  0) AS active_days_last_7,
  COALESCE(wa.active_days_last_30, 0) AS active_days_last_30,
  COALESCE(wa.total_events_last_30,0) AS total_events_last_30,
  COALESCE(wa.sessions_last_30,    0) AS sessions_last_30,

  -- Top feature usage (last 30 days)
  COALESCE(tf.top_events_str, '') AS top_features

FROM user_base ub
LEFT JOIN subscription_info si USING (deviceId)
LEFT JOIN orders             o  ON TRUE
LEFT JOIN web_activity        wa ON TRUE
LEFT JOIN top_features        tf ON TRUE
