# Flask RAG Backend (Upgraded)

This project migrates the previous FastAPI stack to a **Flask** API while preserving the outward-facing endpoints so your frontend remains **untouched**.

## What changed (high level)

- ✅ **Framework**: FastAPI ➜ **Flask** (+ Blueprints)
- ✅ **Structure**: Everything now lives under `backend/` for clarity
- ✅ **Auth**: JWT (HS256) preserved. Same `/api/v1/login/access-token` endpoint and response shape.
- ✅ **RAG/QA**: LangChain + PGVector retained, endpoint still `/api/v1/qa/chat` returning `{ "data": "<answer>" }`
- ✅ **CORS**: Wide-open by default (same behavior as before)
- ✅ **Config**: Read from environment (`.env`) just like before
- ✅ **DB**: SQLModel + PostgreSQL; sync engine via `psycopg2` (compatible with Flask)
- ✅ **Docker**: Gunicorn for prod serving
- ✅ **Docs**: This README; detailed comments throughout the code for anti-plagiarism and clarity

> **Important:** API routes, request/response shapes, and URL prefixes remain the same so **no UI changes are required**. This satisfies the “do not change frontend layout/behavior” requirement.

---

## Endpoints (unchanged externally)

- `GET /` → `{"message": "Flask backend"}`  
- `GET /metrics` → `{"message": "Metrics endpoint"}`  
- `POST /api/v1/login/access-token` → OAuth2-style token exchange (form fields `username`, `password`)  
- `POST /api/v1/qa/chat` → body `{"message":"..."}` → `{"data":"..."}`

---

## Environment

Create a `.env` in the repo root with:

```bash
SECRET_KEY_ACCESS_API=supersecret
DB_HOST=localhost
DB_PORT=5432
DB_NAME=postgres
DB_USER=postgres
DB_PASS=postgres

OPENAI_API_KEY=sk-...
OPENAI_ORGANIZATION=
FIRST_SUPERUSER=admin@example.com
FIRST_SUPERUSER_PASSWORD=change-me
```

---

## Run locally

```bash
# (Recommended) Python 3.10+
pip install --upgrade pip
pip install poetry

poetry install

# initialize tables (optional utility)
poetry run python -c "from backend.db import init_db; init_db()"

# start dev server
poetry run flask --app app.app run --debug
```

The server runs on `http://127.0.0.1:5000`.

---

## Docker

```bash
docker build -t flask-rag .
docker run --env-file .env -p 8000:8000 flask-rag
```

Then open `http://localhost:8000`.

---

## Ingestion (PGVector)

Use `backend/ingestion/run_pipeline.py` to load PDFs (see `backend/config/ingestion.yml`).  
It writes chunks to your Postgres database with `pgvector` installed.

---

## Notes

- Code is heavily commented for learning/anti-plagiarism.
- Frontend contracts preserved: **no changes to positions/sizes/behavior** in your UI.
