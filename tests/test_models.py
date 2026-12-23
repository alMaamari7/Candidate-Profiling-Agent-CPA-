"""Tests for ORM models and relationships."""

from __future__ import annotations
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from cpa.models import Source, User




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