import base64
import hashlib
import json
from pathlib import Path

STORE_PATH = Path(__file__).parent / "users.json"
SALT = b"resume-analyzer-enterprise-salt"


def _load_users() -> list[dict]:
    if not STORE_PATH.exists():
        return []
    try:
        with STORE_PATH.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError:
        return []


def _save_users(users: list[dict]) -> None:
    STORE_PATH.write_text(json.dumps(users, indent=2), encoding="utf-8")


def _hash_password(password: str) -> str:
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), SALT, 120_000)
    return base64.b64encode(digest).decode("utf-8")


def create_user(email: str, password: str) -> bool:
    users = _load_users()
    normalized = email.strip().lower()
    if any(user["email"] == normalized for user in users):
        return False
    users.append({"email": normalized, "password": _hash_password(password)})
    _save_users(users)
    return True


def verify_user(email: str, password: str) -> bool:
    normalized = email.strip().lower()
    users = _load_users()
    candidate = next((user for user in users if user["email"] == normalized), None)
    if candidate is None:
        return False
    return candidate["password"] == _hash_password(password)
