from pathlib import Path
import os

APP_NAME = "SalesManager"
DATA_DIR = Path(os.getenv("LOCALAPPDATA", Path.home())) / APP_NAME
DB_PATH = DATA_DIR / "sales.db"
IMAGE_DIR = DATA_DIR / "encrypted_images"
KEY_PATH = DATA_DIR / "image.key"
DATA_DIR.mkdir(parents=True, exist_ok=True)
IMAGE_DIR.mkdir(parents=True, exist_ok=True)
