# Production-ready Dockerfile for Flask + Gunicorn
FROM python:3.10-slim

# System deps for building wheels (psycopg2, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential gcc curl libpq-dev && \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Poetry install
RUN curl -sSL https://install.python-poetry.org | POETRY_HOME=/opt/poetry python - && \
    ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry && \
    poetry config virtualenvs.create false

# Copy poetry files first (better layer caching)
COPY pyproject.toml ./pyproject.toml
COPY poetry.lock ./poetry.lock

# Install prod deps
RUN poetry install --no-interaction --no-ansi --only main

# Copy source code
COPY app ./backend

# Expose port for Gunicorn
EXPOSE 8000

# Gunicorn with 2 workers, 1 thread each (adjust as needed)
CMD ["gunicorn", "-w", "2", "-b", "0.0.0.0:8000", "backend.app:app"]
