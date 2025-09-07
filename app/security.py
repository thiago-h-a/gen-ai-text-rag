# -*- coding: utf-8 -*-
"""
Security utilities:
- Password hashing/verification (bcrypt via passlib)
- JWT (HS256) token creation & decoding helpers

We mirror the old API contract but adapt to Flask usage.
"""

from __future__ import annotations
from datetime import datetime, timedelta
from typing import Any

from jose import jwt
from passlib.context import CryptContext

from backend.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
ALGORITHM = "HS256"

def create_access_token(subject: str | Any, expires_delta: timedelta) -> str:
    """
    Generate a signed JWT with an expiration and subject claim.
    """
    expire = datetime.utcnow() + expires_delta
    payload = {"exp": expire, "sub": str(subject)}
    return jwt.encode(payload, settings.SECRET_KEY_ACCESS_API, algorithm=ALGORITHM)

def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)

def get_password_hash(password: str) -> str:
    return pwd_context.hash(password)
