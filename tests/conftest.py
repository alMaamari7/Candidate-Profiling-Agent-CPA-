

from collections.abc import Iterator

import pytest
from sqlalchemy import StaticPool, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from cpa.base import Base


@pytest.fixture
def db_session() -> Iterator[Session]:
    """In-memory SQLite session with FK enforcement."""
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    # SQLite hat FK-Constraints standardmäßig AUS — wir schalten sie ein,
    # damit CASCADE funktioniert.
    @event.listens_for(engine, "connect")
    def _enable_fk(dbapi_conn, _connection_record) -> None:  # type: ignore[no-untyped-def]
        cursor = dbapi_conn.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)

    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
        engine.dispose()
