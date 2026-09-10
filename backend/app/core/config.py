"""Application configuration."""

import secrets
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings

SECRET_KEY_FILE = Path(__file__).resolve().parent.parent.parent / ".secret_key"


def _load_or_create_secret_key() -> str:
    if SECRET_KEY_FILE.exists():
        return SECRET_KEY_FILE.read_text().strip()
    key = secrets.token_urlsafe(32)
    SECRET_KEY_FILE.write_text(key)
    return key


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "AI SOC Dashboard"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # Security - set via env var in production; persisted in .secret_key for dev
    SECRET_KEY: str = ""
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    ALGORITHM: str = "HS256"

    # Database
    DATABASE_URL: str = ""
    DATABASE_SYNC_URL: str = ""

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # Rate Limiting
    LOGIN_RATE_LIMIT: int = 5
    REGISTER_RATE_LIMIT: int = 3

    # Bulk Ingestion
    MAX_BULK_SIZE: int = 100

    # AI Engine
    THREAT_DETECTION_ENABLED: bool = True
    ANOMALY_THRESHOLD: float = 0.7
    BRUTE_FORCE_THRESHOLD: int = 10
    BRUTE_FORCE_WINDOW_SECONDS: int = 300

    # GeoIP
    GEOIP_DB_PATH: str = "GeoLite2-City.mmdb"

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    model_config = {"env_file": ".env", "case_sensitive": True}


@lru_cache()
def get_settings() -> Settings:
    s = Settings()
    if not s.SECRET_KEY:
        s.SECRET_KEY = _load_or_create_secret_key()
    return s


settings = get_settings()
