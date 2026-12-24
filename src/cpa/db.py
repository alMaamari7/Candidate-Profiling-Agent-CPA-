"""Database engine and session factory."""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from cpa.base import Base
from cpa.config import get_settings

settings = get_settings()

engine = create_engine(
    settings.database_url,
    echo=settings.debug,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


def get_session() -> Iterator[Session]:
    """FastAPI dependency: yield a Session per request, close afterwards."""
    with SessionLocal() as session:
        yield session


def init_db() -> None:
    """Create all tables if they don't exist."""
    import cpa.models  # noqa: F401 
    Base.metadata.create_all(bind=engine)