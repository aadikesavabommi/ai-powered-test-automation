import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parents[1]

load_dotenv(BASE_DIR / ".env")

AI_MODE = os.getenv("AI_MODE", "mock").strip().lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "").strip()

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "https://jsonplaceholder.typicode.com",
).rstrip("/")

REQUEST_TIMEOUT = int(os.getenv("REQUEST_TIMEOUT", "15"))

DATABASE_PATH = BASE_DIR / os.getenv(
    "DATABASE_PATH", "storage/results.db"
)

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()


def validate_settings():
    if AI_MODE not in {"mock", "live"}:
        raise ValueError("AI_MODE must be mock or live")

    if REQUEST_TIMEOUT <= 0:
        raise ValueError("REQUEST_TIMEOUT must be positive")

    if LOG_LEVEL not in {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}:
        raise ValueError("Invalid logging level")

    if AI_MODE == "live":
        if not OPENAI_API_KEY:
            raise ValueError("OpenAI API key is required in live mode")

        if not OPENAI_MODEL:
            raise ValueError("OpenAI model is required in live mode")