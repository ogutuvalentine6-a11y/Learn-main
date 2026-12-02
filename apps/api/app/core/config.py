from functools import lru_cache
import ipaddress
from urllib.parse import urlsplit

from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


def _is_valid_https_origin(value: str) -> bool:
    if not value or value != value.strip():
        return False
    if any(char.isspace() for char in value) or "\\" in value:
        return False
    if "?" in value or "#" in value or "*" in value:
        return False

    try:
        parsed = urlsplit(value)
        parsed.port  # Access validates the port syntax and range.
    except ValueError:
        return False

    hostname = (parsed.hostname or "").lower()

    if (
        parsed.scheme != "https"
        or not parsed.netloc
        or not hostname
        or parsed.netloc.endswith(":")
        or parsed.path not in ("", "/")
        or parsed.query
        or parsed.fragment
        or parsed.username is not None
        or parsed.password is not None
        or hostname.endswith(".localhost")
    ):
        return False

    try:
        if ipaddress.ip_address(hostname).is_loopback:
            return False
    except ValueError:
        if hostname == "localhost":
            return False

    return True


class Settings(BaseSettings):
    # Environment
    ENV: str = "development"
    COOKIE_SECURE: bool = False

    # Database — env names match legacy (MONGODB_URI)
    MONGODB_URI: str = "mongodb://localhost:27017/learn_db"
    DATABASE_NAME: str = "learn_db"

    # Auth — env name matches legacy (JWT_SECRET)
    JWT_SECRET: str = "change-me-to-a-random-64-char-string"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_DAYS: int = 7
    COOKIE_NAME: str = "token"

    # External services
    CLOUDINARY_CLOUD_NAME: str = ""
    CLOUDINARY_API_KEY: str = ""
    CLOUDINARY_API_SECRET: str = ""
    PAYSTACK_SECRET_KEY: str = ""
    RESEND_API_KEY: str = ""
    RESEND_FROM_EMAIL: str = "onboarding@resend.dev"

    # App
    FRONTEND_URL: str = "http://localhost:3000"
    CORS_ORIGINS: str = ""
    REDIS_URL: str = ""
    TRUSTED_PROXY_IPS: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @model_validator(mode="after")
    def _enforce_production_secrets(self):
        if self.ENV == "production":
            if not self.JWT_SECRET or self.JWT_SECRET == "change-me-to-a-random-64-char-string":
                raise ValueError("JWT_SECRET must be set to a strong secret in production")
            if len(self.JWT_SECRET) < 32:
                raise ValueError("JWT_SECRET must be at least 32 characters in production")
            if not self.COOKIE_SECURE:
                raise ValueError("COOKIE_SECURE must be true in production")
            if not _is_valid_https_origin(self.FRONTEND_URL):
                raise ValueError(
                    "FRONTEND_URL must be a valid HTTPS origin in production"
                )

            for raw_origin in self.CORS_ORIGINS.split(","):
                origin = raw_origin.strip()
                if not origin:
                    continue
                if not _is_valid_https_origin(origin):
                    raise ValueError(
                        "CORS_ORIGINS must contain only valid HTTPS origins "
                        "in production"
                    )
        return self


@lru_cache()
def get_settings() -> Settings:
    return Settings()
