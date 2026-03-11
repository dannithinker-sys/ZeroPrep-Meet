import json
import os
from dotenv import load_dotenv

load_dotenv()

# Calendly
CALENDLY_WEBHOOK_SECRET: str = os.getenv("CALENDLY_WEBHOOK_SECRET", "")
CALENDLY_TOKEN: str = os.getenv("CALENDLY_TOKEN", "")

# 飞书
FEISHU_APP_ID: str = os.getenv("FEISHU_APP_ID", "")
FEISHU_APP_SECRET: str = os.getenv("FEISHU_APP_SECRET", "")
FEISHU_GROUP_CHAT_ID: str = os.getenv("FEISHU_GROUP_CHAT_ID", "")

# 测试模式：True 时发私信给 TEST_USER_OPEN_ID，不发群消息
TEST_MODE: bool = os.getenv("TEST_MODE", "false").lower() == "true"
TEST_USER_OPEN_ID: str = os.getenv("TEST_USER_OPEN_ID", "")

# 受访者 Shuffle 名单（JSON 数组，每项含 name 和 open_id）
_interviewers_raw = os.getenv("INTERVIEWERS", "[]")
try:
    INTERVIEWERS: list[dict] = json.loads(_interviewers_raw)
except Exception:
    INTERVIEWERS = []

# Claude — 优先用 Vertex AI，fallback 用直接 Anthropic API Key
ANTHROPIC_API_KEY: str = os.getenv("ANTHROPIC_API_KEY", "")
ANTHROPIC_VERTEX_PROJECT_ID: str = os.getenv("ANTHROPIC_VERTEX_PROJECT_ID", "")
VERTEX_REGION: str = os.getenv("VERTEX_REGION", "us-east5")

# OpenAI
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")

# Gemini
GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")

# Groq
GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")

# BigQuery 凭证：
#   优先读 BQ_CREDENTIALS_JSON 环境变量（部署环境，JSON 字符串）
#   其次读 BQ_CREDENTIALS_PATH 文件路径（本地开发）
BIGQUERY_PROJECT_ID: str = os.getenv("BIGQUERY_PROJECT_ID", "biblia-sagrada-consigo")
BQ_CREDENTIALS_JSON: str = os.getenv("BQ_CREDENTIALS_JSON", "")
BQ_CREDENTIALS_PATH: str = os.getenv(
    "BQ_CREDENTIALS_PATH",
    "/Users/maomao/claude-workspace/AIO DA/biblia-sagrada-consigo-49a03e18d170.json",
)

# 服务
PORT: int = int(os.getenv("PORT", "8000"))
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")

# Claude 模型
CLAUDE_MODEL: str = "claude-opus-4-5"

# 是否使用 Vertex AI
USE_VERTEX: bool = bool(ANTHROPIC_VERTEX_PROJECT_ID)
