"""Admin-only, masked configuration viewer with audited access."""

import json
import logging
import os
from collections import deque
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query, Request

from app.core.config import get_settings
from app.dependencies import require_role
from app.models.user import UserInDB
from app.services.rate_limiter import enforce, get_client_ip

log = logging.getLogger("admin.credentials")

router = APIRouter(prefix="/api/admin", tags=["admin"])

AUDIT_FILE = os.environ.get("ADMIN_AUDIT_FILE", "/tmp/admin_audit.log")

SAFE_KEYS = [
    "APP_NAME", "app_name",
    "ENVIRONMENT", "environment",
    "DEBUG", "debug",
    "AI_PROVIDER", "ai_provider",
    "AI_MODEL", "ai_model",
    "SMTP_HOST", "smtp_host",
    "SMTP_USER", "smtp_user",
    "SMTP_FROM", "smtp_from",
    "SMTP_PORT", "smtp_port",
    "SMS_PROVIDER", "sms_provider",
    "SMS_FROM", "sms_from",
    "STUN_SERVER_URL", "stun_server_url",
]

SENSITIVE_KEYS = [
    "SECRET_KEY", "secret_key",
    "JWT_SECRET", "jwt_secret",
    "AI_API_KEY", "ai_api_key",
    "SMTP_PASSWORD", "smtp_password",
    "SMS_API_KEY", "sms_api_key",
    "PAYSTACK_SECRET_KEY", "paystack_secret_key",
    "CLOUDINARY_API_SECRET", "cloudinary_api_secret",
]


def _audit(
    user_id: str,
    action: str,
    ip: str = "",
    extra: dict | None = None,
) -> None:
    """Write an audit event without exposing secrets."""
    try:
        entry = {
            "ts": datetime.now(timezone.utc).isoformat(),
            "user_id": user_id,
            "action": action,
            "ip": ip,
            "extra": extra or {},
        }

        parent = os.path.dirname(AUDIT_FILE)
        if parent:
            os.makedirs(parent, exist_ok=True)

        with open(AUDIT_FILE, "a", encoding="utf-8") as file:
            file.write(json.dumps(entry) + "\n")

    except OSError:
        log.exception("Admin audit write failed")


async def _check_admin_rate_limit(request: Request) -> None:
    """Use the application's shared rate limiter."""
    if not await enforce("general", request):
        raise HTTPException(
            status_code=429,
            detail="Rate limit exceeded",
            headers={"Retry-After": "60"},
        )


def _secret_status(value) -> dict:
    """Report whether a secret exists without revealing any characters."""
    present = bool(value)
    return {
        "masked": "********" if present else "",
        "present": present,
    }


@router.get("/credentials")
async def list_credentials(
    request: Request,
    current: UserInDB = Depends(require_role("admin")),
):
    await _check_admin_rate_limit(request)

    user_id = current.id
    ip = get_client_ip(request)

    _audit(user_id, "view_credentials_masked", ip)

    settings = get_settings()

    safe = {}
    sensitive = {}

    for key in SAFE_KEYS:
        value = getattr(settings, key, None)
        if value is not None and value != "":
            safe[key] = str(value)

    for key in SENSITIVE_KEYS:
        value = getattr(settings, key, None)
        if value is not None:
            sensitive[key] = _secret_status(value)

    return {
        "safe": safe,
        "sensitive": sensitive,
        "audited_as": user_id,
        "ts": datetime.now(timezone.utc).isoformat(),
    }


@router.get("/audit-log")
async def audit_log(
    request: Request,
    limit: int = Query(default=100, ge=1, le=500),
    current: UserInDB = Depends(require_role("admin")),
):
    await _check_admin_rate_limit(request)

    user_id = current.id
    ip = get_client_ip(request)

    _audit(user_id, "view_audit_log", ip)

    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as file:
            lines = list(deque(file, maxlen=limit))

        entries = []

        for line in lines:
            if not line.strip():
                continue

            try:
                entries.append(json.loads(line))
            except json.JSONDecodeError:
                log.warning("Skipping malformed admin audit entry")

        return {"entries": entries}

    except FileNotFoundError:
        return {"entries": []}
    except OSError:
        log.exception("Admin audit log could not be read")
        raise HTTPException(
            status_code=500,
            detail="Audit log is temporarily unavailable",
        )
