"""Security tests for the admin credentials viewer."""


async def test_admin_credentials_require_authentication(client):
    response = await client.get("/api/admin/credentials")
    assert response.status_code == 401


async def test_admin_credentials_reject_student(student_client):
    response = await student_client.get("/api/admin/credentials")
    assert response.status_code == 403


async def test_admin_credentials_reject_staff(staff_client):
    response = await staff_client.get("/api/admin/credentials")
    assert response.status_code == 403


async def test_admin_credentials_allow_admin(admin_client):
    response = await admin_client.get("/api/admin/credentials")

    assert response.status_code == 200, response.text

    body = response.json()
    assert "safe" in body
    assert "sensitive" in body
    assert body["audited_as"]


async def test_admin_credentials_remain_masked(admin_client, monkeypatch):
    from app.core.config import get_settings

    sentinel = "NEVER-EXPOSE-THIS-TEST-SECRET-123456789"

    settings = get_settings()
    monkeypatch.setattr(settings, "PAYSTACK_SECRET_KEY", sentinel)

    response = await admin_client.get("/api/admin/credentials")

    assert response.status_code == 200, response.text

    body = response.json()

    assert "JWT_SECRET" in body["sensitive"]
    assert "PAYSTACK_SECRET_KEY" in body["sensitive"]

    secret_info = body["sensitive"]["PAYSTACK_SECRET_KEY"]

    assert secret_info["present"] is True
    assert secret_info["masked"] == "********"
    assert sentinel not in response.text


async def test_admin_audit_log_requires_authentication(client):
    response = await client.get("/api/admin/audit-log")
    assert response.status_code == 401


async def test_admin_audit_log_rejects_student(student_client):
    response = await student_client.get("/api/admin/audit-log")
    assert response.status_code == 403


async def test_admin_audit_log_rejects_staff(staff_client):
    response = await staff_client.get("/api/admin/audit-log")
    assert response.status_code == 403


async def test_admin_audit_log_allows_admin(admin_client):
    response = await admin_client.get("/api/admin/audit-log")

    assert response.status_code == 200, response.text
    assert isinstance(response.json()["entries"], list)


async def test_admin_audit_log_rejects_invalid_limits(admin_client):
    too_small = await admin_client.get(
        "/api/admin/audit-log?limit=0"
    )
    too_large = await admin_client.get(
        "/api/admin/audit-log?limit=501"
    )

    assert too_small.status_code == 422
    assert too_large.status_code == 422


async def test_admin_audit_log_accepts_valid_limit(admin_client):
    response = await admin_client.get(
        "/api/admin/audit-log?limit=1"
    )

    assert response.status_code == 200, response.text
    assert len(response.json()["entries"]) <= 1


async def test_admin_credentials_reveal_endpoint_is_removed(admin_client):
    response = await admin_client.post(
        "/api/admin/credentials/reveal",
        headers={"X-Reveal-Confirm": "REVEAL"},
    )

    assert response.status_code == 404
