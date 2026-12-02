from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from app.core.config import Settings
from app.routers import public_ai


def production_settings(**overrides):
    values = {
        "ENV": "production",
        "JWT_SECRET": "p" * 64,
        "COOKIE_SECURE": True,
        "FRONTEND_URL": "https://learn.example.com",
    }
    values.update(overrides)
    return Settings(**values)


def test_production_rejects_http_cors_origin():
    with pytest.raises(ValidationError):
        production_settings(CORS_ORIGINS="http://learn.example.com")


def test_production_rejects_localhost_cors_origin():
    with pytest.raises(ValidationError):
        production_settings(CORS_ORIGINS="https://localhost:3000")


def test_production_accepts_https_cors_origin():
    settings = production_settings(
        CORS_ORIGINS="https://learn.example.com"
    )
    assert settings.CORS_ORIGINS == "https://learn.example.com"


@pytest.mark.asyncio
async def test_public_ai_session_cookie_is_secure_when_enabled(
    client, monkeypatch
):
    monkeypatch.setattr(
        public_ai, "settings", SimpleNamespace(COOKIE_SECURE=True)
    )

    response = await client.post("/api/public/ai/session")

    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "secure" in cookie
    assert "httponly" in cookie


@pytest.mark.asyncio
async def test_public_ai_session_cookie_allows_local_development(
    client, monkeypatch
):
    monkeypatch.setattr(
        public_ai, "settings", SimpleNamespace(COOKIE_SECURE=False)
    )

    response = await client.post("/api/public/ai/session")

    assert response.status_code == 200
    cookie = response.headers["set-cookie"].lower()
    assert "httponly" in cookie
    assert "secure" not in cookie


def test_production_rejects_frontend_url_with_path():
    with pytest.raises(ValidationError):
        production_settings(FRONTEND_URL="https://learn.example.com/app")


def test_production_rejects_frontend_url_with_credentials():
    with pytest.raises(ValidationError):
        production_settings(
            FRONTEND_URL="https://user:pass@learn.example.com"
        )


def test_production_rejects_invalid_cors_port():
    with pytest.raises(ValidationError):
        production_settings(CORS_ORIGINS="https://learn.example.com:99999")


def test_production_rejects_cors_origin_with_path():
    with pytest.raises(ValidationError):
        production_settings(CORS_ORIGINS="https://learn.example.com/app")
