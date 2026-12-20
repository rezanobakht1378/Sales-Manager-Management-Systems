from pathlib import Path
import os
import sys
from dotenv import load_dotenv

PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")

RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", PROJECT_DIR))
FONT_PATH = RESOURCE_DIR / "assets" / "Vazirmatn-Regular.ttf"
FONT_BOLD_PATH = RESOURCE_DIR / "assets" / "Vazirmatn-Bold.ttf"

APP_NAME = os.getenv("APP_NAME", "SalesManager")
DEFAULT_DATA_DIR = Path(os.getenv("LOCALAPPDATA", Path.home())) / APP_NAME
DATA_DIR = Path(os.getenv("DATA_DIR") or DEFAULT_DATA_DIR).expanduser()
DB_PATH = Path(os.getenv("DB_PATH") or (DATA_DIR / "sales.db")).expanduser()
IMAGE_DIR = Path(os.getenv("IMAGE_DIR") or (DATA_DIR / "encrypted_images")).expanduser()
KEY_PATH = Path(os.getenv("ENCRYPTION_KEY_PATH") or (DATA_DIR / "image.key")).expanduser()

INITIAL_ADMIN_USERNAME = os.getenv("INITIAL_ADMIN_USERNAME", "admin")
INITIAL_ADMIN_PASSWORD = os.getenv("INITIAL_ADMIN_PASSWORD", "ChangeMe123!")

DATA_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
KEY_PATH.parent.mkdir(parents=True, exist_ok=True)
