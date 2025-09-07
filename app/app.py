# -*- coding: utf-8 -*-
"""
Flask application entrypoint.

Key goals vs previous FastAPI app:
- Keep identical external endpoints (paths + response shapes) so the frontend
  does not need any changes (no impact on layout/behavior).
- Provide simple health and metrics routes.
- Register API blueprints under /api/v1 and /api/v1/qa, matching the old paths.
"""

from __future__ import annotations
from flask import Flask, jsonify
from flask_cors import CORS

from backend.config import settings
from backend.routes.auth import auth_bp
from backend.routes.qa import qa_bp

def create_app() -> Flask:
    app = Flask(__name__)

    # Allow browsers anywhere to call the API (parity with old CORS "*")
    CORS(app, supports_credentials=True)

    # Root + metrics (unchanged responses)
    @app.get("/")
    def root():
        # Preserve old JSON shape
        return jsonify({"message": "Flask app"})

    @app.get("/metrics")
    def metrics():
        # Preserve old JSON shape
        return jsonify({"message": "Metrics endpoint"})

    # Register API blueprints with the same prefixes as before
    app.register_blueprint(auth_bp, url_prefix=settings.API_V1_STR)         # /api/v1
    app.register_blueprint(qa_bp,   url_prefix=f"{settings.API_V1_STR}/qa") # /api/v1/qa

    return app

# Gunicorn / Flask CLI entry
app = create_app()
