from pathlib import Path
import os
import sys

APP_NAME = "SalesManager"
DATA_DIR = Path(os.getenv("LOCALAPPDATA", Path.home())) / APP_NAME
DB_PATH = DATA_DIR / "sales.db"
IMAGE_DIR = DATA_DIR / "encrypted_images"
KEY_PATH = DATA_DIR / "image.key"
PROJECT_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))
FONT_PATH = PROJECT_DIR / "assets" / "Vazirmatn-Regular.ttf"
FONT_BOLD_PATH = PROJECT_DIR / "assets" / "Vazirmatn-Bold.ttf"
DATA_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
