# -*- coding: utf-8 -*-
"""
Authentication endpoints.

We keep the same contract as before:
- POST /api/v1/login/access-token
  Accepts form fields 'username' and 'password' (OAuth2-style),
  returns: {"access_token":"...", "token_type":"bearer"}
"""

from __future__ import annotations
from datetime import timedelta

from flask import Blueprint, request, jsonify, abort

from backend.config import settings
from backend.db import get_session
from backend.security import create_access_token
from backend.models.user import Token
from backend.crud.users import authenticate

auth_bp = Blueprint("auth", __name__)

@auth_bp.post("/login/access-token")
def login_access_token():
    """
    Exchange form credentials for a JWT access token. This mirrors the previous
    FastAPI OAuth2 flow but in Flask.
    """
    # Accept x-www-form-urlencoded or JSON; prioritize form to mirror OAuth2
    form = request.form or {}
    data = form if form else (request.get_json(silent=True) or {})

    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        abort(400, description="Missing 'username' or 'password'")

    with get_session() as session:
        user = authenticate(session, email=username, password=password)
        if not user:
            abort(400, description="Incorrect email or password")
        if not user.is_active:
            abort(400, description="Inactive user")

        expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        token_str = create_access_token(user.id, expires_delta=expires)

    # Match prior response schema
    return jsonify(Token(access_token=token_str).model_dump())
