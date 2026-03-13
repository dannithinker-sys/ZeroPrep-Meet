# ZeroPrep-Meet 🤖

**English** | [中文](#中文)

> Automate your user interview prep — the moment someone books, your team gets a full behavioral brief.

No more manually pulling data before every user interview. ZeroPrep-Meet connects Calendly to your data warehouse and Feishu, so when a user books an interview slot, your team instantly receives:

- 📊 Their subscription status, payment history, and activity metrics
- 🧠 3 AI-generated behavioral insights (powered by Groq Llama 3.3 70B — free)
- 🎯 A randomly assigned interviewer from your team rotation
- 📅 A calendar invite automatically sent to all participants

**Zero prep. Full context. Every time.**

---

## Architecture

```mermaid
flowchart LR
    A[User books on Calendly] -->|webhook| B[FastAPI / Render]
    B --> C[BigQuery\nUser profile query]
    C --> D[Groq AI\nGenerate insights]
    D --> E[Feishu Bot\nSend card to group]
    B --> F[Feishu Calendar\nCreate event + invite]
```

---

## Features

- **Calendly webhook** — fires the moment a booking is confirmed
- **BigQuery user profile** — customizable SQL template, works with any schema
- **AI insights** — Groq Llama 3.3 70B (free tier, no cost)
- **Random interviewer assignment** — configurable team rotation list
- **Feishu interactive card** — rich card with user data, insights, and @mention
- **Feishu calendar invite** — auto-creates event and invites the assigned interviewer
- **Fallback name lookup** — if Calendly email isn't in DB, looks up by name in a Feishu sheet
- **@mention Q&A** — team members can @mention the bot to ask follow-up questions (requires Claude API)
- **Test mode** — sends DMs instead of group messages for safe testing

---

## Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/dannithinker-sys/ZeroPrep-Meet.git
cd ZeroPrep-Meet
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

```bash
cp .env.example .env
# Edit .env with your values — see comments in the file
```

Minimum required variables to get started:

| Variable | Description |
|---|---|
| `FEISHU_APP_ID` | Feishu app ID |
| `FEISHU_APP_SECRET` | Feishu app secret |
| `FEISHU_GROUP_CHAT_ID` | Target group chat ID |
| `CALENDLY_WEBHOOK_SECRET` | From Calendly developer settings |
| `GROQ_API_KEY` | Free key from [console.groq.com](https://console.groq.com) |
| `BIGQUERY_PROJECT_ID` | Your GCP project |
| `BQ_MYSQL_DATASET` | Dataset with user/subscription tables |
| `FIREBASE_PROJECT_ID` | Firebase project |
| `FIREBASE_DATASET` | Analytics dataset |
| `BQ_CREDENTIALS_JSON` | GCP service account JSON (as string) |

### 4. Customize your event definitions

Edit `tools/event_definitions.py` to map your product's analytics event names to descriptions. This controls which events appear in the user profile card.

### 5. Customize the SQL query

Edit `sql_templates/user_profile.sql` to match your database schema. The template uses `{bq_project}`, `{mysql_dataset}`, `{firebase_project}`, and `{firebase_dataset}` as placeholders — no code changes needed.

### 6. Run locally

```bash
python server.py
# or
uvicorn server:app --reload
```

### 7. Set up Calendly webhook

In Calendly → Integrations → Webhooks, create a webhook pointing to:
```
https://your-domain.com/webhooks/calendly
```
Subscribe to the `invitee.created` event.

### 8. Set up Feishu bot

1. Create a Feishu app at [open.feishu.cn](https://open.feishu.cn)
2. Enable **Send Messages** and **Calendar** permissions
3. Subscribe to the `im.message.receive_v1` event and point it to:
   ```
   https://your-domain.com/feishu-event
   ```
4. Add the bot to your team group

---

## Deploy to Render

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy)

1. Fork this repo
2. Connect to [Render](https://render.com) and create a new Web Service from your fork
3. Set all environment variables from `.env.example` in the Render dashboard
4. Deploy — `render.yaml` handles the rest

> **Keep it alive**: Render free tier spins down after inactivity. Use [UptimeRobot](https://uptimerobot.com) to ping `/health` every 5 minutes.

---

## Project Structure

```
ZeroPrep-Meet/
├── server.py                    # FastAPI app, webhook routes
├── config.py                    # All configuration via env vars
├── state.py                     # In-memory interview state
├── render.yaml                  # Render deployment config
├── sql_templates/
│   └── user_profile.sql         # Customizable BigQuery query
├── handlers/
│   ├── calendly.py              # Calendly webhook handler
│   └── feishu_event.py          # Feishu @mention handler
└── tools/
    ├── event_definitions.py     # Your analytics event dictionary
    ├── feishu_sender.py         # Feishu card & message sender
    ├── feishu_calendar.py       # Feishu calendar event creator
    ├── feishu_user_lookup.py    # Spreadsheet fallback lookup
    └── query_bigquery.py        # BigQuery client & formatter
```

---

## Tech Stack

- **Python 3.11** + FastAPI
- **Groq** — Llama 3.3 70B for AI insights (free)
- **Anthropic Claude** — optional, for @mention Q&A with tool_use
- **Google BigQuery** — user behavior data
- **Feishu Open API** — messages, calendar, spreadsheet
- **Render** — 24/7 deployment

---

## License

MIT

---

---

# 中文

> 用户一旦预约访谈，你的团队立刻收到完整行为简报——不需要任何手动准备。

每次用户访谈前手动查数据是一件痛苦的事。ZeroPrep-Meet 把 Calendly 和你的数据仓库、飞书打通，用户一旦完成预约，团队群里立刻自动收到：

- 📊 用户订阅状态、付费记录、近期活跃数据
- 🧠 3条 AI 生成的行为洞察（基于 Groq Llama 3.3 70B，完全免费）
- 🎯 从团队名单中随机抽签指定本次访谈负责人
- 📅 自动创建飞书日历事件并邀请所有参与人

**零备调。全上下文。每一次。**

---

## 架构

```mermaid
flowchart LR
    A[用户在 Calendly 完成预约] -->|Webhook| B[FastAPI / Render]
    B --> C[BigQuery\n查询用户画像]
    C --> D[Groq AI\n生成数据洞察]
    D --> E[飞书 Bot\n发送卡片到群]
    B --> F[飞书日历\n创建事件 + 邀请]
```

---

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/dannithinker-sys/ZeroPrep-Meet.git
cd ZeroPrep-Meet
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置环境变量

```bash
cp .env.example .env
# 按照 .env.example 里的注释填写各项配置
```

最少需要填写的变量：

| 变量 | 说明 |
|---|---|
| `FEISHU_APP_ID` / `FEISHU_APP_SECRET` | 飞书应用凭证 |
| `FEISHU_GROUP_CHAT_ID` | 发通知的飞书群 ID |
| `CALENDLY_WEBHOOK_SECRET` | Calendly Webhook 签名密钥 |
| `GROQ_API_KEY` | 免费申请：[console.groq.com](https://console.groq.com) |
| `BIGQUERY_PROJECT_ID` 等 | BigQuery 数据源配置 |

### 4. 定制埋点事件字典

编辑 `tools/event_definitions.py`，把你产品的埋点事件名映射到中文/英文描述。这决定了用户卡片里展示哪些行为数据。

### 5. 定制 SQL 查询

编辑 `sql_templates/user_profile.sql`，让查询匹配你的数据库表结构。占位符（`{bq_project}`、`{mysql_dataset}` 等）会在运行时自动替换，无需改动 Python 代码。

### 6. 本地运行

```bash
uvicorn server:app --reload
```

### 7. 配置 Calendly Webhook

在 Calendly → 集成 → Webhooks 里，创建 Webhook 指向：
```
https://你的域名/webhooks/calendly
```
订阅 `invitee.created` 事件。

### 8. 配置飞书机器人

1. 在[飞书开放平台](https://open.feishu.cn)创建应用
2. 开启**发送消息**、**日历**权限
3. 订阅 `im.message.receive_v1` 事件，回调地址：
   ```
   https://你的域名/feishu-event
   ```
4. 将机器人添加到目标群

---

## 部署到 Render

1. Fork 本仓库
2. 在 [Render](https://render.com) 创建 Web Service，连接 Fork 后的仓库
3. 在 Render 控制台的 Environment 页面，填写 `.env.example` 中所有变量
4. 部署，`render.yaml` 已配置好启动命令

> **防止休眠**：Render 免费版在无流量时会休眠。用 [UptimeRobot](https://uptimerobot.com) 每 5 分钟 ping 一次 `/health` 即可保活。

---

## License

MIT
