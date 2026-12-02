"""
Admin-only credentials viewer — hardened & self-contained.
Works with this project's auth (UPPERCASE config attrs, `id` in JWT payload).
Does NOT rely on any specific auth module import — decodes JWT inline.
"""
import json
import os
import time
import logging
from collections import defaultdict
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials

from app.core.config import get_settings

log = logging.getLogger("admin.credentials")
router = APIRouter(prefix="/api/admin", tags=["admin"])
bearer = HTTPBearer(auto_error=False)

AUDIT_FILE = os.environ.get("ADMIN_AUDIT_FILE", "/tmp/admin_audit.log")
RATE_WINDOW = 60.0
RATE_LIMIT = 30
_hits: dict[str, list[float]] = defaultdict(list)


SENSITIVE_KEYS = [
    "SECRET_KEY", "secret_key", "JWT_SECRET", "jwt_secret",
    "AI_API_KEY", "ai_api_key",
    "SMTP_PASSWORD", "smtp_password",
    "SMS_API_KEY", "sms_api_key",
    "PAYSTACK_SECRET_KEY", "paystack_secret_key",
    "CLOUDINARY_API_SECRET", "cloudinary_api_secret",
]

SAFE_KEYS = [
    "APP_NAME", "app_name", "ENVIRONMENT", "environment", "DEBUG", "debug",
    "AI_PROVIDER", "ai_provider", "AI_MODEL", "ai_model",
    "SMTP_HOST", "smtp_host", "SMTP_USER", "smtp_user", "SMTP_FROM", "smtp_from", "SMTP_PORT", "smtp_port",
    "SMS_PROVIDER", "sms_provider", "SMS_FROM", "sms_from",
    "STUN_SERVER_URL", "stun_server_url",
]


def _get(s, *names, default=None):
    """Get attribute from settings, trying each name (case-tolerant)."""
    for name in names:
        val = getattr(s, name, None)
        if val is not None:
            return val
    return default


def _mask(value, show: int = 4) -> str:
    if not value:
        return ""
    v = str(value)
    if len(v) <= show * 2:
        return "*" * len(v)
    return v[:show] + "…" + v[-show:]


def _audit(user_id, action: str, ip: str = "", extra: Optional[dict] = None):
    try:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "action": action,
            "ip": ip,
            "extra": extra or {},
        }
        with open(AUDIT_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")
    except Exception as e:
        log.warning("audit write failed: %s", e)


def _rate_check(user_key: str):
    now = time.time()
    hits = [t for t in _hits[user_key] if now - t < RATE_WINDOW]
    if len(hits) >= RATE_LIMIT:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded")
    hits.append(now)
    _hits[user_key] = hits


def _decode_jwt(token: str) -> dict:
    """Decode JWT using project's real SECRET_KEY (tries all case variants)."""
    try:
        from jose import jwt as _jwt
    except ImportError:
        try:
            import jwt as _jwt  # type: ignore
        except ImportError:
            raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "JWT library not available")

    s = get_settings()
    secret = _get(s, "SECRET_KEY", "secret_key", "JWT_SECRET", "jwt_secret",
                  "ACCESS_TOKEN_SECRET", "access_token_secret", default="")
    if not secret:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "No JWT secret configured in settings")

    try:
        return _jwt.decode(token, secret, algorithms=["HS256"])
    except Exception as e:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"Invalid token: {e}")


def _user_id_from_claims(payload: dict) -> str:
    """Extract user id from JWT — matches project's payload (id, sub, user_id)."""
    for key in ("id", "sub", "user_id", "email", "idNumber"):
        val = payload.get(key)
        if val is not None:
            return str(val)
    return "?"


async def _require_admin(
    request: Request,
    creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer),
) -> dict:
    token = None
    if creds and creds.scheme.lower() == "bearer":
        token = creds.credentials
    if not token:
        # Try all plausible cookie names this project might use.
        cookie_names = [
            "access_token", "token", "auth", "session",
            "learn_token", "learnmain_token", "jwt", "accessToken",
            getattr(get_settings(), "COOKIE_NAME", "learn_token"),
        ]
        for cname in cookie_names:
            if not cname:
                continue
            val = request.cookies.get(cname)
            if val:
                token = val
                break
    if not token:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Not authenticated")

    payload = _decode_jwt(token)
    role = (payload.get("role") or payload.get("user_role") or payload.get("userRole") or "").lower()
    if role != "admin":
        ip = request.client.host if request.client else ""
        _audit(_user_id_from_claims(payload), "admin_denied_nonadmin", ip, {"role": role})
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin role required")

    return payload


@router.get("/credentials")
async def list_credentials(request: Request, claims: dict = Depends(_require_admin)):
    uid = _user_id_from_claims(claims)
    _rate_check(uid)
    _audit(uid, "view_credentials_masked", request.client.host if request.client else "")

    s = get_settings()
    safe = {}
    sensitive = {}
    for key in SAFE_KEYS:
        val = getattr(s, key, None)
        if val is not None and val != "":
            safe[key] = str(val)
    for key in SENSITIVE_KEYS:
        val = getattr(s, key, None)
        if val is not None:
            sensitive[key] = {"masked": _mask(str(val)), "present": bool(val)}
    return {
        "safe": safe,
        "sensitive": sensitive,
        "audited_as": uid,
        "ts": datetime.now(timezone.utc).isoformat(),
    }


@router.post("/credentials/reveal")
async def reveal_credentials(
    request: Request,
    x_reveal_confirm: str = Header(default=""),
    claims: dict = Depends(_require_admin),
):
    uid = _user_id_from_claims(claims)
    _rate_check(uid)
    if x_reveal_confirm != "REVEAL":
        _audit(uid, "reveal_denied", request.client.host if request.client else "")
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Missing X-Reveal-Confirm: REVEAL header")
    _audit(uid, "reveal_full", request.client.host if request.client else {})

    s = get_settings()
    out = {}
    for key in SENSITIVE_KEYS:
        val = getattr(s, key, None)
        if val is not None and val != "":
            out[key] = str(val)
    return {"sensitive": out, "ts": datetime.now(timezone.utc).isoformat()}


@router.get("/audit-log")
async def audit_log(
    request: Request,
    claims: dict = Depends(_require_admin),
    limit: int = 100,
):
    uid = _user_id_from_claims(claims)
    _rate_check(uid)
    _audit(uid, "view_audit_log", request.client.host if request.client else "")
    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()[-limit:]
        return {"entries": [json.loads(l) for l in lines if l.strip()]}
    except FileNotFoundError:
        return {"entries": []}
