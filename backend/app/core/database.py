from collections.abc import Generator
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Declarative base class for all ASTER ORM models."""


def normalize_database_url(url: str) -> str:
    """Ensure Render/Heroku postgres:// or postgresql:// URLs use the psycopg v3 driver."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://") :]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://") :]
    return url


def create_db_engine(database_url: str | None = None) -> Engine:
    """Create a configured SQLAlchemy engine for PostgreSQL or another target URL."""
    settings = get_settings()
    url = normalize_database_url(database_url or settings.database_url)

    engine_kwargs: dict = {
        "echo": settings.db_echo,
        "pool_pre_ping": True,
    }
    if not url.startswith("sqlite"):
        engine_kwargs.update(
            {
                "pool_size": settings.db_pool_size,
                "max_overflow": settings.db_max_overflow,
                "pool_recycle": 1800,
            }
        )

    return create_engine(url, **engine_kwargs)


engine = create_db_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False)


def get_db() -> Generator[Session, None, None]:
    """Yield a per-request SQLAlchemy session and close it on completion."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def verify_database_connection(target_engine: Engine | None = None) -> bool:
    """Verify live database connectivity with a lightweight SELECT 1 check."""
    active_engine = target_engine or engine
    with active_engine.connect() as conn:
        result = conn.execute(text("SELECT 1")).scalar_one()
        return result == 1
