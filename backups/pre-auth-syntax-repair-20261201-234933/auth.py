from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Response
from bson import ObjectId

from app.core.config import get_settings
from app.core.security import (
    create_access_token, create_password_reset_token, create_session_id,
    hash_password, hash_reset_token, verify_password,
    create_totp_secret, verify_totp, create_recovery_codes, hash_recovery_code,
)
from app.db.mongodb import get_database
from app.dependencies import get_current_user
from app.models.user import LanguageCode
from app.models.user import (
    LoginResponse,
    RegisterResponse,
    UserInDB,
    UserLogin,
    UserPublic,
    UserRegister,
)
from app.services.logger import log_action
from app.services.rate_limiter import enforce
from fastapi import Request
from pydantic import BaseModel, EmailStr, Field

router = APIRouter(prefix="/api", tags=["auth"])
settings = get_settings()


def _set_auth_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=settings.COOKIE_NAME,
        value=token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_DAYS * 24 * 3600,
        httponly=True,
        samesite="lax",
        secure=settings.COOKIE_SECURE,
        path="/",
    )


@router.post("/auth-register", response_model=RegisterResponse, status_code=201)
async def register(payload: UserRegister, request: Request):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many requests")

    db = get_database()
    email_lc = payload.email.lower()

    if await db.users.find_one({"email": email_lc}):
        raise HTTPException(status_code=409, detail="Email already registered")
    if await db.users.find_one({"idNumber": payload.idNumber}):
        raise HTTPException(status_code=409, detail="idNumber already registered")

    now = datetime.now(timezone.utc)
    doc = {
        "idNumber": payload.idNumber,
        "fullName": payload.fullName,
        "email": email_lc,
        "phone": payload.phone,
        "location": payload.location,
        "school": payload.school,
        "fieldOfStudy": payload.fieldOfStudy,
        "courseOfStudy": payload.courseOfStudy,
        "password": hash_password(payload.password),
        "role": "student",
        "status": "active",
        "emailVerified": False,
        "createdAt": now,
        "updatedAt": now,
    }
    result = await db.users.insert_one(doc)
    await log_action(
        actorId=str(result.inserted_id), action="register", target=email_lc
    )
    return {"id": str(result.inserted_id), "email": email_lc}


@router.post("/auth-login", response_model=LoginResponse)
async def login(payload: UserLogin, response: Response, request: Request):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many requests")

    db = get_database()
    doc = await db.users.find_one({"email": payload.email.lower()})
    if not doc or not verify_password(payload.password, doc["password"]):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    if doc.get("status") == "blocked":
        raise HTTPException(status_code=403, detail="Account blocked")

    session_id = create_session_id()
    await db.auth_sessions.insert_one({
        "sessionId": session_id,
        "userId": doc["_id"],
        "createdAt": datetime.now(timezone.utc),
        "expiresAt": datetime.now(timezone.utc) + timedelta(days=settings.ACCESS_TOKEN_EXPIRE_DAYS),
        "revokedAt": None,
        "mfaVerified": not bool(doc.get("mfaEnabled", False)),
        "mfaPending": bool(doc.get("mfaEnabled", False)),
    })

    if doc.get("mfaEnabled", False):
        return {
            "id": str(doc["_id"]),
            "role": doc["role"],
            "email": doc["email"],
            "fullName": doc["fullName"],
            "mfaRequired": True,
            "pendingSessionId": session_id,
        }

    token = create_access_token(
        user_id=str(doc["_id"]), role=doc["role"], email=doc["email"], session_id=session_id
    )
    _set_auth_cookie(response, token)
    return {
        "id": str(doc["_id"]),
        "role": doc["role"],
        "email": doc["email"],
        "fullName": doc["fullName"],
    }


@router.post("/auth-sessions/revoke-all")
async def revoke_all_sessions(current: UserInDB = Depends(get_current_user)):
    now = datetime.now(timezone.utc)
    result = await get_database().auth_sessions.update_many(
        {"userId": ObjectId(current.id), "revokedAt": None},
        {"$set": {"revokedAt": now}},
    )
    await log_action(actorId=current.id, action="auth_sessions_revoke_all", target=current.id)
    return {"revoked": result.modified_count}


@router.post("/auth-logout")
async def logout(
    response: Response,
    current: UserInDB = Depends(get_current_user),
    request: Request = None,
):
    token = request.cookies.get(settings.COOKIE_NAME) if request else None
    if token:
        payload = __import__("app.core.security", fromlist=["decode_token"]).decode_token(token)
        sid = payload.get("sid") if payload else None
        if sid:
            await get_database().auth_sessions.update_one(
                {"sessionId": sid, "userId": ObjectId(current.id)},
                {"$set": {"revokedAt": datetime.now(timezone.utc)}},
            )
    response.delete_cookie(settings.COOKIE_NAME, path="/")
    await log_action(actorId=current.id, action="auth_logout", target=current.id)
    return {"ok": True}


@router.get("/auth-me", response_model=UserPublic)
async def me(current: UserInDB = Depends(get_current_user)):
    data = current.model_dump(by_alias=False)
    data.pop("password", None)
    return UserPublic.model_validate(data)


from pydantic import BaseModel as _PM


class _LanguageUpdate(_PM):
    language: LanguageCode


@router.patch("/auth-me/language")
async def update_language(
    payload: _LanguageUpdate,
    current: UserInDB = Depends(get_current_user),
):
    """Change the authenticated user's preferred language."""
    from datetime import datetime, timezone
    from bson import ObjectId
    from app.db.mongodb import get_database

    now = datetime.now(timezone.utc)
    await get_database().users.update_one(
        {"_id": ObjectId(current.id)},
        {"$set": {"language": payload.language, "updatedAt": now}},
    )
    await log_action(
        actorId=current.id,
        action="user_language_change",
        target=current.id,
        meta={"language": payload.language},
    )
    return {"ok": True, "language": payload.language}


class PasswordChangeRequest(BaseModel):
    currentPassword: str = Field(min_length=1)
    newPassword: str

    @classmethod
    def validate_new_password(cls, value: str) -> str:
        from app.models.user import _validate_password
        return _validate_password(value)


class MFAEnrollResponse(BaseModel):
    secret: str
    otpauthUri: str
    recoveryCodes: list[str]


class MFAVerifyRequest(BaseModel):
    code: str = Field(min_length=6, max_length=12)


class PasswordResetRequest(BaseModel):
    email: EmailStr


class PasswordResetConfirm(BaseModel):
    token: str = Field(min_length=32)
    newPassword: str


@router.post("/auth-password/change")
async def change_password(payload: PasswordChangeRequest, current: UserInDB = Depends(get_current_user)):
    payload.newPassword = PasswordChangeRequest.validate_new_password(payload.newPassword)
    db = get_database()
    doc = await db.users.find_one({"_id": ObjectId(current.id)})
    if not doc or not verify_password(payload.currentPassword, doc["password"]):
        raise HTTPException(status_code=401, detail="Current password is incorrect")

    await db.users.update_one(
        {"_id": ObjectId(current.id)},
        {"$set": {"password": hash_password(payload.newPassword), "updatedAt": datetime.now(timezone.utc)}},
    )
    await db.auth_sessions.update_many(
        {"userId": ObjectId(current.id), "revokedAt": None},
        {"$set": {"revokedAt": datetime.now(timezone.utc)}},
    )
    await log_action(actorId=current.id, action="auth_password_change", target=current.id)
    return {"ok": True}


@router.post("/auth-password/reset-request")
async def request_password_reset(payload: PasswordResetRequest, request: Request):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many requests")
    db = get_database()
    doc = await db.users.find_one({"email": payload.email.lower()})
    if doc:
        token = create_password_reset_token()
        now = datetime.now(timezone.utc)
        await db.password_reset_tokens.insert_one({
            "userId": doc["_id"],
            "tokenHash": hash_reset_token(token),
            "expiresAt": now + timedelta(minutes=30),
            "usedAt": None,
            "createdAt": now,
        })
        try:
            if settings.RESEND_API_KEY:
                from app.services.email_service import send_email
                reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"
                await send_email(
                    doc["email"],
                    "Reset your Learn password",
                    f"<p>Use this secure link to reset your password:</p><p><a href=\"{reset_url}\">Reset password</a></p><p>The link expires in 30 minutes.</p>",
                )
        except Exception:
            await db.password_reset_tokens.update_one({"tokenHash": hash_reset_token(token)}, {"$set": {"deliveryFailed": True}})
        await log_action(actorId=str(doc["_id"]), action="auth_password_reset_requested", target=str(doc["_id"]))
    return {"ok": True, "message": "If the account exists, reset instructions have been requested."}


@router.post("/auth-password/reset")
async def confirm_password_reset(payload: PasswordResetConfirm):
    payload.newPassword = PasswordChangeRequest.validate_new_password(payload.newPassword)
    db = get_database()
    token_hash = hash_reset_token(payload.token)
    now = datetime.now(timezone.utc)
    reset = await db.password_reset_tokens.find_one({
        "tokenHash": token_hash,
        "usedAt": None,
        "expiresAt": {"$gt": now},
    })
    if not reset:
        raise HTTPException(status_code=400, detail="Reset token is invalid or expired")

    await db.password_reset_tokens.update_one({"_id": reset["_id"]}, {"$set": {"usedAt": now}})
    await db.users.update_one(
        {"_id": reset["userId"]},
        {"$set": {"password": hash_password(payload.newPassword), "updatedAt": now}},
    )
    await db.auth_sessions.update_many(
        {"userId": reset["userId"], "revokedAt": None},
        {"$set": {"revokedAt": now}},
    )
    await log_action(actorId=str(reset["userId"]), action="auth_password_reset", target=str(reset["userId"]))
    return {"ok": True}


@router.post("/auth-mfa/enroll", response_model=MFAEnrollResponse)
async def mfa_enroll(current: UserInDB = Depends(get_current_user)):
    db = get_database()
    secret = create_totp_secret()
    recovery_codes = create_recovery_codes()
    await db.users.update_one(
        {"_id": ObjectId(current.id)},
        {"$set": {
            "mfaPendingSecret": secret,
            "mfaRecoveryCodeHashes": [hash_recovery_code(code) for code in recovery_codes],
            "updatedAt": datetime.now(timezone.utc),
        }},
    )
    await log_action(actorId=current.id, action="mfa_enrollment_started", target=current.id)
    return {
        "secret": secret,
        "otpauthUri": f"otpauth://totp/Learn:{current.email}?secret={secret}&issuer=Learn",
        "recoveryCodes": recovery_codes,
    }


@router.post("/auth-mfa/verify")
async def mfa_verify(payload: MFAVerifyRequest, current: UserInDB = Depends(get_current_user)):
    db = get_database()
    doc = await db.users.find_one({"_id": ObjectId(current.id)})
    secret = doc.get("mfaPendingSecret") or doc.get("mfaSecret")
    if not secret or not verify_totp(secret, payload.code):
        raise HTTPException(status_code=401, detail="Invalid MFA code")
    await db.users.update_one(
        {"_id": ObjectId(current.id)},
        {"$set": {"mfaEnabled": True, "mfaSecret": secret, "updatedAt": datetime.now(timezone.utc)}, "$unset": {"mfaPendingSecret": ""}},
    )
    await log_action(actorId=current.id, action="mfa_enabled", target=current.id)
    return {"ok": True, "mfaEnabled": True}


class MFALoginVerifyRequest(BaseModel):
    pendingSessionId: str = Field(min_length=32)
    code: str = Field(min_length=6, max_length=12)


@router.post("/auth-mfa/login")
async def mfa_login_verify(payload: MFALoginVerifyRequest, response: Response, request: Request):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many MFA attempts")
    db = get_database()
    session = await db.auth_sessions.find_one({
        "sessionId": payload.pendingSessionId,
        "mfaPending": True,
        "revokedAt": None,
    })
    if not session:
        raise HTTPException(status_code=401, detail="Invalid pending MFA session")
    expires_at = session.get("expiresAt")
    if not isinstance(expires_at, datetime):
        await db.auth_sessions.update_one(
            {"sessionId": payload.pendingSessionId},
            {"$set": {"revokedAt": datetime.now(timezone.utc)}},
        )
        raise HTTPException(status_code=401, detail="MFA challenge expired")
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        await db.auth_sessions.update_one(
            {"sessionId": payload.pendingSessionId},
            {"$set": {"revokedAt": datetime.now(timezone.utc)}},
        )
        raise HTTPException(status_code=401, detail="MFA challenge expired")            raise HTTPException(status_code=401, detail="MFA challenge expired")
    doc = await db.users.find_one({"_id": session["userId"]})
    if not doc or not doc.get("mfaEnabled") or not verify_totp(doc.get("mfaSecret", ""), payload.code):
        raise HTTPException(status_code=401, detail="Invalid MFA code")
    now = datetime.now(timezone.utc)
    await db.auth_sessions.update_one(
        {"sessionId": payload.pendingSessionId},
        {"$set": {"mfaVerified": True, "mfaPending": False, "mfaVerifiedAt": now}},
    )
    token = create_access_token(
        user_id=str(doc["_id"]), role=doc["role"], email=doc["email"], session_id=payload.pendingSessionId
    )
    _set_auth_cookie(response, token)
    await log_action(actorId=str(doc["_id"]), action="mfa_login_verified", target=str(doc["_id"]))
    return {"ok": True, "id": str(doc["_id"]), "role": doc["role"]}


class MFAPendingRecoveryRequest(BaseModel):
    pendingSessionId: str = Field(min_length=32)
    recoveryCode: str = Field(min_length=8, max_length=20)


@router.post("/auth-mfa/recover-login")
async def mfa_pending_recover(payload: MFAPendingRecoveryRequest, response: Response, request: Request):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many recovery attempts")

    db = get_database()
    session = await db.auth_sessions.find_one({
        "sessionId": payload.pendingSessionId,
        "mfaPending": True,
        "revokedAt": None,
    })
    if not session:
        raise HTTPException(status_code=401, detail="Invalid pending MFA session")

    expires_at = session.get("expiresAt")
    if not isinstance(expires_at, datetime):
        await db.auth_sessions.update_one(
            {"sessionId": payload.pendingSessionId},
            {"$set": {"revokedAt": datetime.now(timezone.utc)}},
        )
        raise HTTPException(status_code=401, detail="MFA challenge expired")
    if expires_at.tzinfo is None:
        expires_at = expires_at.replace(tzinfo=timezone.utc)
    if expires_at <= datetime.now(timezone.utc):
        await db.auth_sessions.update_one(
            {"sessionId": payload.pendingSessionId},
            {"$set": {"revokedAt": datetime.now(timezone.utc)}},
        )
        raise HTTPException(status_code=401, detail="MFA challenge expired")
    doc = await db.users.find_one({"_id": session["userId"]})
    if not doc:
        raise HTTPException(status_code=401, detail="Invalid user")
    code_hash = hash_recovery_code(payload.recoveryCode)
    hashes = doc.get("mfaRecoveryCodeHashes", [])
    if code_hash not in hashes:
        raise HTTPException(status_code=401, detail="Invalid recovery code")

    now = datetime.now(timezone.utc)
    remaining = [value for value in hashes if value != code_hash]
    await db.users.update_one(
        {"_id": doc["_id"]},
        {"$set": {"mfaEnabled": False, "mfaRecoveryCodeHashes": remaining, "updatedAt": now}, "$unset": {"mfaSecret": "", "mfaPendingSecret": ""}},
    )
    await db.auth_sessions.update_many(
        {"userId": doc["_id"], "revokedAt": None},
        {"$set": {"revokedAt": now}},
    )
    await db.auth_sessions.update_one(
        {"sessionId": payload.pendingSessionId},
        {"$set": {"revokedAt": None, "mfaVerified": True, "mfaPending": False, "mfaVerifiedAt": now}},
    )
    token = create_access_token(
        user_id=str(doc["_id"]), role=doc["role"], email=doc["email"], session_id=payload.pendingSessionId
    )
    _set_auth_cookie(response, token)
    await log_action(actorId=str(doc["_id"]), action="mfa_login_recovery_used", target=str(doc["_id"]))
    return {"ok": True, "id": str(doc["_id"]), "role": doc["role"]}


class MFARecoveryRequest(BaseModel):
    recoveryCode: str = Field(min_length=8, max_length=20)


@router.post("/auth-mfa/recover")
async def mfa_recover(payload: MFARecoveryRequest, request: Request, current: UserInDB = Depends(get_current_user)):
    if not await enforce("auth", request):
        raise HTTPException(status_code=429, detail="Too many recovery attempts")
    db = get_database()
    doc = await db.users.find_one({"_id": ObjectId(current.id)})
    code_hash = hash_recovery_code(payload.recoveryCode)
    hashes = doc.get("mfaRecoveryCodeHashes", [])
    if code_hash not in hashes:
        raise HTTPException(status_code=401, detail="Invalid recovery code")
    remaining = [value for value in hashes if value != code_hash]
    now = datetime.now(timezone.utc)
    await db.users.update_one(
        {"_id": ObjectId(current.id)},
        {"$set": {"mfaEnabled": False, "mfaRecoveryCodeHashes": remaining, "updatedAt": now}, "$unset": {"mfaSecret": "", "mfaPendingSecret": ""}},
    )
    await db.auth_sessions.update_many({"userId": ObjectId(current.id), "revokedAt": None}, {"$set": {"revokedAt": now}})
    await log_action(actorId=current.id, action="mfa_recovery_used", target=current.id)
    return {"ok": True, "mfaEnabled": False}

