import os
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")

CURRENT_DIR = str(BASE_DIR) + os.sep
DOWNLOAD_DIR = BASE_DIR / "downloads"
DATABASE_DIR = BASE_DIR / "database"
TEMPLATES_DIR = BASE_DIR / "templates"
SESSION_FILE = BASE_DIR / "session.json"

DOWNLOAD_DIR.mkdir(exist_ok=True)
DATABASE_DIR.mkdir(exist_ok=True)

REELS_EXCEL = DATABASE_DIR / "reels.xlsx"
PENDIENTES_EXCEL = DATABASE_DIR / "pendientes.xlsx"


def _env_bool(name, default=False):
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _env_int(name, default):
    value = os.getenv(name)
    return int(value) if value not in (None, "") else default


def _env_list(name):
    value = os.getenv(name, "")
    if not value.strip():
        return []
    return [item.strip() for item in value.split(",") if item.strip()]


IS_ENABLED_REELS_SCRAPER = _env_bool("IS_ENABLED_REELS_SCRAPER", True)
IS_ENABLED_AUTO_POSTER = _env_bool("IS_ENABLED_AUTO_POSTER", True)
IS_REMOVE_FILES = _env_bool("IS_REMOVE_FILES", True)
LIKE_AND_VIEW_COUNTS_DISABLED = _env_bool("LIKE_AND_VIEW_COUNTS_DISABLED", True)
DISABLE_COMMENTS = _env_bool("DISABLE_COMMENTS", False)
IS_POST_TO_STORY = _env_bool("IS_POST_TO_STORY", False)

IS_ENABLED_YOUTUBE_SCRAPING = _env_bool("IS_ENABLED_YOUTUBE_SCRAPING", False)

SCRAPER_INTERVAL_MIN_HOURS = _env_int("SCRAPER_INTERVAL_MIN_HOURS", 12)
SCRAPER_INTERVAL_MAX_HOURS = _env_int("SCRAPER_INTERVAL_MAX_HOURS", 20)
POSTING_INTERVAL_MIN_HOURS = _env_int("POSTING_INTERVAL_MIN_HOURS", 4)
POSTING_INTERVAL_MAX_HOURS = _env_int("POSTING_INTERVAL_MAX_HOURS", 12)
REMOVE_FILE_AFTER_MINS = _env_int("REMOVE_FILE_AFTER_MINS", 20)
YOUTUBE_SCRAPING_INTERVAL_IN_MINS = _env_int("YOUTUBE_SCRAPING_INTERVAL_IN_MINS", 120)
FETCH_LIMIT = _env_int("FETCH_LIMIT", 3)
TOTAL_REELS_TO_ANALYZE = _env_int("TOTAL_REELS_TO_ANALYZE", 10)
TOP_REELS_TO_DOWNLOAD = _env_int("TOP_REELS_TO_DOWNLOAD", 3)

USERNAME = os.getenv("INSTAGRAM_USERNAME", "")
PASSWORD = os.getenv("INSTAGRAM_PASSWORD", "")
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
ACCOUNTS = _env_list("INSTAGRAM_ACCOUNTS")
CHANNEL_LINKS = _env_list("YOUTUBE_CHANNEL_LINKS")
HASHTAGS = os.getenv("POST_HASHTAGS", "")
TIMEZONE = os.getenv("TIMEZONE", "America/Santiago")
