import hashlib
import jwt
from datetime import datetime, timedelta, timezone
from typing import Optional

SECRET_KEY = "greengrid-ai-secret-2026"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_HOURS = 24


def _hash(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


USERS_DB = {
    "admin@greengrid.io": {
        "email": "admin@greengrid.io",
        "name": "Alex Morgan",
        "role": "Admin",
        "avatar": "AM",
        "hashed_password": _hash("password123"),
    },
    "manager@greengrid.io": {
        "email": "manager@greengrid.io",
        "name": "Sam Patel",
        "role": "Facility Manager",
        "avatar": "SP",
        "hashed_password": _hash("manager123"),
    },
}


def verify_password(plain: str, hashed: str) -> bool:
    return _hash(plain) == hashed


def get_user(email: str):
    return USERS_DB.get(email)


def authenticate_user(email: str, password: str):
    user = get_user(email)
    if not user:
        return None
    if not verify_password(password, user["hashed_password"]):
        return None
    return user


def create_access_token(data: dict) -> str:
    to_encode = data.copy()
    expire = datetime.now(timezone.utc) + timedelta(hours=ACCESS_TOKEN_EXPIRE_HOURS)
    to_encode["exp"] = expire.timestamp()
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email = payload.get("sub")
        if not email:
            return None
        return get_user(email)
    except Exception:
        return None
