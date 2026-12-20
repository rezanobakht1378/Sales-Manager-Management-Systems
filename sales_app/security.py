import os, base64, hashlib, hmac
from pathlib import Path
from cryptography.fernet import Fernet
from .config import KEY_PATH, IMAGE_DIR

ITERATIONS = 310_000

def hash_password(password: str, salt: bytes | None = None):
    salt = salt or os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return base64.b64encode(salt).decode(), base64.b64encode(digest).decode()

def verify_password(password: str, salt_b64: str, hash_b64: str) -> bool:
    salt = base64.b64decode(salt_b64)
    expected = base64.b64decode(hash_b64)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, ITERATIONS)
    return hmac.compare_digest(actual, expected)

def _fernet():
    if not KEY_PATH.exists():
        KEY_PATH.write_bytes(Fernet.generate_key())
        try:
            os.chmod(KEY_PATH, 0o600)
        except OSError:
            pass
    return Fernet(KEY_PATH.read_bytes())

def _safe_folder_name(value: str) -> str:
    # Keep directory names portable and prevent path traversal.
    cleaned = "".join(ch for ch in str(value) if ch.isalnum() or ch in ("-", "_"))
    return cleaned[:60] or "user"

def encrypt_image(source_path: str, order_id: int, employee_id: int, username: str) -> str:
    raw = Path(source_path).read_bytes()
    token = _fernet().encrypt(raw)
    user_dir = IMAGE_DIR / f"user_{_safe_folder_name(username)}"
    employee_dir = user_dir / f"employee_{int(employee_id)}"
    employee_dir.mkdir(parents=True, exist_ok=True)
    dest = employee_dir / f"order_{int(order_id)}.enc"
    dest.write_bytes(token)
    try:
        os.chmod(dest, 0o600)
    except OSError:
        pass
    return str(dest)

def decrypt_image(encrypted_path: str) -> bytes:
    return _fernet().decrypt(Path(encrypted_path).read_bytes())
