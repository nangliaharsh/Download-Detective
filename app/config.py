from pathlib import Path
import os

APP_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DETECTIVE_DB", APP_DIR.parent / ".detective.db"))
DEFAULT_ROOT = Path.home() / "Downloads"

LARGE_FILE_BYTES = 500 * 1024 * 1024
STALE_DAYS = 30
MAX_UNDO_ITEMS = 100
