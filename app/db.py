# -*- coding: utf-8 -*-
"""
Database session management (SQLModel + SQLAlchemy) tailored for Flask.

- Provides a global sync engine for psycopg2.
- Exposes a context-managed session generator `get_session()`.
- Includes a convenience `init_db()` to create tables.
"""

from __future__ import annotations
from contextlib import contextmanager
from typing import Iterator

from sqlmodel import SQLModel, create_engine, Session
from backend.config import settings
from loguru import logger

# Create a global sync engine
engine = create_engine(settings.SYNC_DATABASE_URI, echo=False)

@contextmanager
def get_session() -> Iterator[Session]:
    """
    Create a short-lived session per usage. In a real app, you might integrate
    with per-request lifecycles. This keeps things simple and explicit.
    """
    session = Session(engine)
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def init_db() -> None:
    """
    Create all SQLModel tables. Import models before creating metadata.
    """
    from backend.models.user import User, Item  # noqa: F401
    logger.info("Creating database tables (if not exist)")
    SQLModel.metadata.create_all(engine)
