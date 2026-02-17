import json
import os
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
TMP_DIR = PROJECT_ROOT / ".tmp"
RAW_DIR = TMP_DIR / "raw"
SUMMARIES_DIR = TMP_DIR / "summaries"
DRAFTS_DIR = TMP_DIR / "drafts"
DB_PATH = PROJECT_ROOT / "posts.db"


def load_env():
    """Load environment variables from .env file."""
    load_dotenv(PROJECT_ROOT / ".env")


def ensure_dirs():
    """Create .tmp subdirectories if they don't exist."""
    for d in [RAW_DIR, SUMMARIES_DIR, DRAFTS_DIR]:
        d.mkdir(parents=True, exist_ok=True)


def today_str():
    """Return today's date as YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")


def load_json(path):
    """Load and return JSON from a file path."""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    """Save data as JSON to a file path."""
    ensure_dirs()
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False, default=str)


def truncate(text, max_len=280):
    """Truncate text to max_len, adding ellipsis if needed."""
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "\u2026"
