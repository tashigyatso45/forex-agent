"""Central settings loaded from .env. Use this everywhere; never read env directly."""
import os
from dotenv import load_dotenv

load_dotenv()


def _required(key: str) -> str:
    v = os.getenv(key)
    if not v:
        raise RuntimeError(f"Missing required env var: {key}")
    return v


ANTHROPIC_API_KEY = _required("ANTHROPIC_API_KEY")
DATABASE_URL = _required("DATABASE_URL")

OANDA_API_TOKEN = _required("OANDA_API_TOKEN")
OANDA_ACCOUNT_ID = _required("OANDA_ACCOUNT_ID")
OANDA_ENV = os.getenv("OANDA_ENV", "practice")

FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY", "")
FRED_API_KEY = os.getenv("FRED_API_KEY", "")

MODE = os.getenv("MODE", "advisor")
DEMO_ACCOUNT = os.getenv("DEMO_ACCOUNT", "true").lower() == "true"

MODEL_HAIKU = "claude-haiku-4-5-20251001"
MODEL_SONNET = "claude-sonnet-4-6"
MODEL_OPUS = "claude-opus-4-6"
