from datetime import datetime, timedelta, timezone
import secrets

import bcrypt
import hashlib
import hmac
import base64
import struct
from jose import jwt

from app.core.config import get_settings

settings = get_settings()

BCRYPT_ROUNDS = 12  # matches legacy lib/auth.ts hashPassword


def hash_password(password: str) -> str:
    return bcrypt.hashpw(
        password.encode("utf-8"), bcrypt.gensalt(rounds=BCRYPT_ROUNDS)
    ).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except (ValueError, TypeError):
        return False


def create_access_token(user_id: str, role: str, email: str, session_id: str | None = None) -> str:
    """JWT payload matches legacy {id, role, email} with 7-day expiry."""
    now = datetime.now(timezone.utc)
    payload = {
        "id": user_id,
        "role": role,
        "email": email,
        "sid": session_id,
        "iat": now,
        "exp": now + timedelta(days=settings.ACCESS_TOKEN_EXPIRE_DAYS),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.ALGORITHM)


def create_password_reset_token() -> str:
    return secrets.token_urlsafe(32)


def create_session_id() -> str:
    return secrets.token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def create_totp_secret() -> str:
    raw = secrets.token_bytes(20)
    return base64.b32encode(raw).decode("ascii").rstrip("=")


def _base32_decode(secret: str) -> bytes:
    padded = secret.upper() + "=" * ((8 - len(secret) % 8) % 8)
    return base64.b32decode(padded)


def totp(secret: str, timestamp: int | None = None, step: int = 30, digits: int = 6) -> str:
    counter = int((timestamp if timestamp is not None else datetime.now(timezone.utc).timestamp()) // step)
    msg = struct.pack(">Q", counter)
    digest = hmac.new(_base32_decode(secret), msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    value = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return str(value % (10 ** digits)).zfill(digits)


def verify_totp(secret: str, code: str, timestamp: int | None = None) -> bool:
    if not code.isdigit():
        return False
    now = int(timestamp if timestamp is not None else datetime.now(timezone.utc).timestamp())
    return any(hmac.compare_digest(totp(secret, now + (step * 30)), code) for step in (-1, 0, 1))


def create_recovery_codes(count: int = 10) -> list[str]:
    return [secrets.token_hex(5).upper() for _ in range(count)]


def hash_recovery_code(code: str) -> str:
    return hashlib.sha256(code.strip().upper().encode("utf-8")).hexdigest()


def decode_token(token: str) -> dict | None:
    try:
        return jwt.decode(token, settings.JWT_SECRET, algorithms=[settings.ALGORITHM])
    except Exception:
        return None
