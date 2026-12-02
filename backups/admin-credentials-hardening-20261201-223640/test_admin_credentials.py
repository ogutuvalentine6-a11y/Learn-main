"""Security tests for the admin credentials viewer."""

async def test_admin_credentials_reveal_endpoint_is_removed(admin_client):
    response = await admin_client.post(
        "/api/admin/credentials/reveal",
        headers={"X-Reveal-Confirm": "REVEAL"},
    )
    assert response.status_code == 404


async def test_admin_credentials_remain_masked(admin_client, monkeypatch):
    from app.core.config import get_settings

    sentinel = "NEVER-EXPOSE-THIS-TEST-SECRET-123456789"
    settings = get_settings()
    monkeypatch.setattr(settings, "PAYSTACK_SECRET_KEY", sentinel)

    response = await admin_client.get("/api/admin/credentials")

    assert response.status_code == 200, response.text
    body = response.json()
    assert "JWT_SECRET" in body["sensitive"]

    secret_info = body["sensitive"]["JWT_SECRET"]
    assert secret_info["present"] is True
    assert secret_info["masked"] != sentinel
    assert sentinel not in response.text
