

import os
from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import StaticPool, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from cpa.base import Base
from cpa.config import get_settings
from cpa.db import get_session
from cpa.main import app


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



@pytest.fixture
def client(db_session: Session) -> Iterator[TestClient]:
    """TestClient with get_session overridden to the test DB."""
    def _override() -> Iterator[Session]:
        yield db_session

    app.dependency_overrides[get_session] = _override
    try:
        yield TestClient(app)
    finally:
        app.dependency_overrides.clear()


@pytest.fixture(autouse=True)
def _debug_mode() -> Iterator[None]:
    """Enable debug mode for tests so cookies work over HTTP."""
    original = os.environ.get("CPA_DEBUG")
    os.environ["CPA_DEBUG"] = "true"
    get_settings.cache_clear()
    yield
    if original is None:
        os.environ.pop("CPA_DEBUG", None)
    else:
        os.environ["CPA_DEBUG"] = original
    get_settings.cache_clear()