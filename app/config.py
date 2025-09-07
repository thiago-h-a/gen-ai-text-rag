# -*- coding: utf-8 -*-
"""
Configuration loader for the Flask app.

We intentionally avoid heavy frameworks here and read from environment variables
to keep deployment simple and predictable. This mirrors the old project shape but
with cleaned names and additional docstrings for clarity.
"""

from __future__ import annotations
import os
import sys
from dataclasses import dataclass
from loguru import logger

@dataclass
class Settings:
    # API information
    API_VERSION: str = os.getenv("API_VERSION", "v1")
    PROJECT_NAME: str = os.getenv("PROJECT_NAME", "flask-langchain-rag")

    # Security
    SECRET_KEY_ACCESS_API: str = os.getenv("SECRET_KEY_ACCESS_API", "change-me")

    # Database
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: str = os.getenv("DB_PORT", "5432")
    DB_NAME: str = os.getenv("DB_NAME", "postgres")
    DB_PASS: str = os.getenv("DB_PASS", "postgres")
    DB_USER: str = os.getenv("DB_USER", "postgres")

    # OpenAI
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_ORGANIZATION: str = os.getenv("OPENAI_ORGANIZATION", "")

    # Auth
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(60 * 24 * 8)))

    # Bootstrap superuser (optional helper)
    FIRST_SUPERUSER: str = os.getenv("FIRST_SUPERUSER", "admin@example.com")
    FIRST_SUPERUSER_PASSWORD: str = os.getenv("FIRST_SUPERUSER_PASSWORD", "changeme")

    @property
    def API_V1_STR(self) -> str:
        return f"/api/{self.API_VERSION}"

    @property
    def SYNC_DATABASE_URI(self) -> str:
        # Synchronous URI for Flask + SQLModel (psycopg2)
        return f"postgresql+psycopg2://{self.DB_USER}:{self.DB_PASS}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"

# Initialize logger format similar to the original
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level}</level> | <level>{message}</level>",
    level="DEBUG",
)

settings = Settings()
logger.debug(f"Loaded settings. API prefix: {settings.API_V1_STR}")
