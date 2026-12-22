"""All settings in one place. Values come from the .env file."""
import os

from dotenv import load_dotenv

load_dotenv()

# ---- LLM ----
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "anthropic").lower()  # "anthropic" or "gemini"
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
DEFAULT_MODELS = {"anthropic": "claude-sonnet-5-5", "gemini": "gemini-3.8-flash"}
MODEL = os.getenv("MODEL") or DEFAULT_MODELS.get(LLM_PROVIDER)

# ---- Cal.com ----
CAL_API_KEY = os.getenv("CAL_API_KEY")              # cal_live_... or cal_test_...
CAL_EVENT_TYPE_ID = os.getenv("CAL_EVENT_TYPE_ID")  # the meeting type to book, e.g. 123456
CAL_BASE_URL = "https://api.cal.com/v2"

# If no Cal.com key is set, a fake in-memory calendar is used so you can test right away.
USE_MOCK_CALENDAR = not CAL_API_KEY

# ---- App ----
TIMEZONE = os.getenv("TIMEZONE", "Asia/Kolkata")
# Ask "are you sure?" in the terminal before booking or cancelling anything
CONFIRM_ACTIONS = os.getenv("CONFIRM_ACTIONS", "true").lower() == "true"
