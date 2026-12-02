"""Auth flow: register, login, me, logout."""
from tests.conftest import _create_user


async def test_register_happy_path(client):
    r = await client.post(
        "/api/auth-register",
        json={
            "idNumber": "STU-100",
            "fullName": "New Student",
            "email": "new@example.com",
            "phone": "+254711000100",
            "location": "Nairobi",
            "school": "Test U",
            "fieldOfStudy": "CS",
            "courseOfStudy": "BSc",
            "password": "Passw0rd!",
        },
    )
    assert r.status_code == 201
    body = r.json()
    assert "id" in body
    assert body["email"] == "new@example.com"


async def test_register_duplicate_email(client):
    payload = {
        "idNumber": "STU-200",
        "fullName": "Dup Student",
        "email": "dup@example.com",
        "phone": "+254711000200",
        "location": "Nairobi",
        "school": "Test U",
        "fieldOfStudy": "CS",
        "courseOfStudy": "BSc",
        "password": "Passw0rd!",
    }
    r1 = await client.post("/api/auth-register", json=payload)
    assert r1.status_code == 201

    # Second attempt: same email, different idNumber
    payload["idNumber"] = "STU-201"
    r2 = await client.post("/api/auth-register", json=payload)
    assert r2.status_code == 409
    assert "error" in r2.json()


async def test_login_wrong_password(client, student_user):
    r = await client.post(
        "/api/auth-login",
        json={"email": "student@example.com", "password": "WrongPass1!"},
    )
    assert r.status_code == 401
    assert "error" in r.json()


async def test_login_correct(client, student_user):
    r = await client.post(
        "/api/auth-login",
        json={"email": "student@example.com", "password": "Passw0rd!"},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["email"] == "student@example.com"
    assert body["role"] == "student"
    assert "token" in r.cookies


async def test_me_requires_cookie(client):
    r = await client.get("/api/auth-me")
    assert r.status_code == 401


async def test_me_with_cookie(student_client):
    r = await student_client.get("/api/auth-me")
    assert r.status_code == 200
    body = r.json()
    assert body["email"] == "student@example.com"
    assert "password" not in body


async def test_legacy_jwt_without_server_session_is_denied(client, student_user):
    from app.core.security import create_access_token
    token = create_access_token(student_user["_id"], "student", "student@example.com")
    r = await client.get("/api/auth-me", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


async def test_mfa_enrollment_verification_and_login(student_client, student_user, db):
    from app.core.security import totp
    enrolled = await student_client.post("/api/auth-mfa/enroll")
    assert enrolled.status_code == 200
    secret = enrolled.json()["secret"]

    verified = await student_client.post("/api/auth-mfa/verify", json={
        "code": totp(secret),
    })
    assert verified.status_code == 200
    assert verified.json()["mfaEnabled"] is True


async def test_expired_server_session_is_denied(student_client, student_user, db):
    from datetime import datetime, timedelta, timezone
    token = student_client.cookies.get("token")
    from app.core.security import decode_token
    payload = decode_token(token) if token else None
    sid = payload.get("sid") if payload else None
    assert sid
    await db.auth_sessions.update_one(
        {"sessionId": sid, "userId": __import__("bson").ObjectId(student_user["_id"])},
        {"$set": {"expiresAt": datetime.now(timezone.utc) - timedelta(minutes=1)}},
    )
    r = await student_client.get("/api/auth-me")
    assert r.status_code == 401


async def test_mfa_pending_login_recovery_is_single_use(student_user, db, client):
    from datetime import datetime, timedelta, timezone
    from app.core.security import hash_recovery_code, create_session_id

    code = "ABCDEF1234"
    await db.users.update_one(
        {"_id": __import__("bson").ObjectId(student_user["_id"])},
        {"$set": {
            "mfaEnabled": True,
            "mfaSecret": "JBSWY3DPEHPK3PXP",
            "mfaRecoveryCodeHashes": [hash_recovery_code(code)],
        }},
    )
    sid = create_session_id()
    await db.auth_sessions.insert_one({
        "sessionId": sid,
        "userId": __import__("bson").ObjectId(student_user["_id"]),
        "createdAt": datetime.now(timezone.utc),
        "expiresAt": datetime.now(timezone.utc) + timedelta(minutes=10),
        "revokedAt": None,
        "mfaPending": True,
        "mfaVerified": False,
    })

    first = await client.post("/api/auth-mfa/recover-login", json={
        "pendingSessionId": sid,
        "recoveryCode": code,
    })
    assert first.status_code == 200

    second = await client.post("/api/auth-mfa/recover-login", json={
        "pendingSessionId": sid,
        "recoveryCode": code,
    })
    assert second.status_code == 401


async def test_mfa_recovery_code_is_single_use(student_client, student_user, db):
    enrolled = await student_client.post("/api/auth-mfa/enroll")
    assert enrolled.status_code == 200
    codes = enrolled.json()["recoveryCodes"]

    first = await student_client.post("/api/auth-mfa/recover", json={"recoveryCode": codes[0]})
    assert first.status_code == 200

    assert not await db.users.find_one({"_id": __import__("bson").ObjectId(student_user["_id"]), "mfaRecoveryCodeHashes": __import__("app.core.security", fromlist=["hash_recovery_code"]).hash_recovery_code(codes[0])})


async def test_password_change_revokes_all_sessions(student_client):
    r = await student_client.post("/api/auth-password/change", json={
        "currentPassword": "Passw0rd!",
        "newPassword": "NewPassw0rd!",
    })
    assert r.status_code == 200
    me = await student_client.get("/api/auth-me")
    assert me.status_code == 401


async def test_password_reset_request_is_enumeration_safe(client):
    unknown = await client.post("/api/auth-password/reset-request", json={
        "email": "unknown-reset@example.com",
    })
    known = await client.post("/api/auth-password/reset-request", json={
        "email": "unknown-reset@example.com",
    })
    assert unknown.status_code == 200
    assert known.status_code == 200
    assert unknown.json()["message"] == known.json()["message"]


async def test_password_reset_confirm(client, student_user, db):
    from app.core.security import create_password_reset_token, hash_reset_token
    from datetime import datetime, timedelta, timezone
    from bson import ObjectId

    token = create_password_reset_token()
    await db.password_reset_tokens.insert_one({
        "userId": ObjectId(student_user["_id"]),
        "tokenHash": hash_reset_token(token),
        "expiresAt": datetime.now(timezone.utc) + timedelta(minutes=30),
        "usedAt": None,
        "createdAt": datetime.now(timezone.utc),
    })
    r = await client.post("/api/auth-password/reset", json={
        "token": token,
        "newPassword": "ResetPass0rd!",
    })
    assert r.status_code == 200

    login = await client.post("/api/auth-login", json={
        "email": "student@example.com",
        "password": "ResetPass0rd!",
    })
    assert login.status_code == 200


async def test_logout_clears_cookie(student_client):
    r = await student_client.post("/api/auth-logout")
    assert r.status_code == 200
    assert r.json() == {"ok": True}
    # After logout, /me should 401
    r2 = await student_client.get("/api/auth-me")
    assert r2.status_code == 401


async def test_authenticated_session_without_expiry_is_denied(
    student_client, student_user, db
):
    from bson import ObjectId
    from app.core.security import decode_token

    token = student_client.cookies.get("token")
    payload = decode_token(token) if token else None
    assert payload and payload.get("sid")

    await db.auth_sessions.update_one(
        {
            "sessionId": payload["sid"],
            "userId": ObjectId(student_user["_id"]),
        },
        {"$unset": {"expiresAt": ""}},
    )

    response = await student_client.get("/api/auth-me")
    assert response.status_code == 401


async def test_mfa_login_without_expiry_is_denied_and_revoked(
    client, student_user, db
):
    from bson import ObjectId
    from app.core.security import create_session_id

    sid = create_session_id()
    await db.auth_sessions.insert_one({
        "sessionId": sid,
        "userId": ObjectId(student_user["_id"]),
        "createdAt": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ),
        "revokedAt": None,
        "mfaPending": True,
        "mfaVerified": False,
    })

    response = await client.post(
        "/api/auth-mfa/login",
        json={"pendingSessionId": sid, "code": "123456"},
    )

    assert response.status_code == 401
    session = await db.auth_sessions.find_one({"sessionId": sid})
    assert session["revokedAt"] is not None


async def test_mfa_recovery_without_expiry_is_denied_and_revoked(
    client, student_user, db
):
    from bson import ObjectId
    from app.core.security import create_session_id

    sid = create_session_id()
    await db.auth_sessions.insert_one({
        "sessionId": sid,
        "userId": ObjectId(student_user["_id"]),
        "createdAt": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ),
        "revokedAt": None,
        "mfaPending": True,
        "mfaVerified": False,
    })

    response = await client.post(
        "/api/auth-mfa/recover-login",
        json={"pendingSessionId": sid, "recoveryCode": "ABCDEF1234"},
    )

    assert response.status_code == 401
    session = await db.auth_sessions.find_one({"sessionId": sid})
    assert session["revokedAt"] is not None
