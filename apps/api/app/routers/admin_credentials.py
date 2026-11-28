"""
Admin-only credentials viewer — hardened.
- require_role("admin") — JWT must have admin role
- Masked values by default (show 4 chars)
- Reveal requires confirmation header "X-Reveal-Confirm: REVEAL"
- Every access logged to audit trail
- Rate limit: 30 requests / 60s per admin
"""
import os
import time
import logging
from datetime import datetime, timezone
from collections import defaultdict
from fastapi import APIRouter, Depends, Header, HTTPException, Request, status

from app.security.permissions import CurrentUser, require_role
from app.core.config import get_settings

router = APIRouter(prefix="/api/admin", tags=["admin"])
log = logging.getLogger("admin.credentials")

AUDIT_FILE = os.environ.get("ADMIN_AUDIT_FILE", "/tmp/admin_audit.log")
RATE_WINDOW = 60.0
RATE_LIMIT = 30
_hits: dict[int, list[float]] = defaultdict(list)

SENSITIVE_KEYS = [
    "secret_key", "ai_api_key", "ai_embedding_api_key",
    "smtp_password", "sms_api_key", "twilio_auth_token",
    "paystack_secret_key", "cloudinary_api_secret",
    "jwt_secret", "encryption_key",
]

SAFE_KEYS = [
    "app_name", "environment", "debug",
    "ai_provider", "ai_model",
    "smtp_host", "smtp_user", "smtp_from",
    "sms_provider", "sms_from",
    "stun_server_url",
]


def _mask(value: str, show: int = 4) -> str:
    if not value:
        return ""
    v = str(value)
    if len(v) <= show * 2:
        return "*" * len(v)
    return v[:show] + "…" + v[-show:]


def _audit(user_id: int, action: str, ip: str = "", extra: dict | None = None):
    try:
        line = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "action": action,
            "ip": ip,
            "extra": extra or {},
        }
        with open(AUDIT_FILE, "a", encoding="utf-8") as f:
            import json
            f.write(json.dumps(line) + "\n")
    except Exception as e:
        log.warning("audit write failed: %s", e)


def _rate_check(user_id: int):
    now = time.time()
    hits = [t for t in _hits[user_id] if now - t < RATE_WINDOW]
    if len(hits) >= RATE_LIMIT:
        raise HTTPException(status.HTTP_429_TOO_MANY_REQUESTS, "Rate limit exceeded")
    hits.append(now)
    _hits[user_id] = hits


@router.get("/credentials")
async def list_credentials(
    request: Request,
    user: CurrentUser = Depends(require_role("admin")),
):
    _rate_check(user.id)
    _audit(user.id, "view_credentials_masked", request.client.host if request.client else "")

    s = get_settings()
    safe = {}
    sensitive = {}
    for key in SAFE_KEYS:
        val = getattr(s, key, None)
        if val is not None:
            safe[key] = str(val)
    for key in SENSITIVE_KEYS:
        val = getattr(s, key, None)
        if val is not None:
            sensitive[key] = {
                "masked": _mask(str(val)),
                "present": bool(val),
            }
    return {
        "safe": safe,
        "sensitive": sensitive,
        "audited_as": user.id,
        "ts": datetime.now(timezone.utc).isoformat(),
    }


@router.post("/credentials/reveal")
async def reveal_credentials(
    request: Request,
    x_reveal_confirm: str = Header(default=""),
    user: CurrentUser = Depends(require_role("admin")),
):
    _rate_check(user.id)
    if x_reveal_confirm != "REVEAL":
        _audit(user.id, "reveal_denied", request.client.host if request.client else "")
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Missing X-Reveal-Confirm: REVEAL header")
    _audit(user.id, "reveal_full", request.client.host if request.client else {})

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
    user: CurrentUser = Depends(require_role("admin")),
    limit: int = 100,
):
    _rate_check(user.id)
    _audit(user.id, "view_audit_log", request.client.host if request.client else "")
    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as f:
            lines = f.readlines()[-limit:]
        import json
        return {"entries": [json.loads(l) for l in lines if l.strip()]}
    except FileNotFoundError:
        return {"entries": []}
