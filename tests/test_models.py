"""Tests for ORM models and relationships."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from cpa.base import Base
from cpa.models import Source, User


@pytest.fixture
def db_session() -> Iterator[Session]:
    """In-memory SQLite session with FK enforcement."""
    engine: Engine = create_engine("sqlite:///:memory:")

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


def test_user_source_relationship(db_session: Session) -> None:
    """A Source attached to a User is reachable from both sides."""
    user = User(
        email="alice@example.com",
        first_name="Alice",
        last_name="Example",
        hashed_password="not-a-real-hash",
    )
    source = Source(
        user=user,  # ← über die Relationship, nicht über user_id!
        name="Lebenslauf",
        kind="pdf",
        location="data/sources/1/cv.pdf",
        content_hash="a" * 64,
    )

    db_session.add(source)
    db_session.commit()

    # Frisch aus der DB laden (nicht das gleiche Python-Objekt)
    db_session.expire_all()

    loaded_user = db_session.get(User, user.id)
    assert loaded_user is not None
    assert len(loaded_user.sources) == 1
    assert loaded_user.sources[0].name == "Lebenslauf"

    loaded_source = db_session.get(Source, source.id)
    assert loaded_source is not None
    assert loaded_source.user is not None
    assert loaded_source.user.email == "alice@example.com"