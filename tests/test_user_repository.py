"""Tests for UserRepository."""

from __future__ import annotations

from sqlalchemy.orm import Session

from cpa.models import User
from cpa.repositories import UserRepository


def _make_user(email: str = "alice@example.com") -> User:
    """Helper: build a User instance (not persisted)."""
    return User(
        email=email,
        first_name="Alice",
        last_name="Example",
        hashed_password="not-a-real-hash",
    )


def test_add_and_get(db_session: Session) -> None:
    """add() persists; get() retrieves by id."""
    repo = UserRepository(db_session)
    user = _make_user()

    repo.add(user)
    db_session.commit()
    db_session.expire_all()

    loaded = repo.get(user.id)
    assert loaded is not None
    assert loaded.email == "alice@example.com"


def test_get_returns_none_for_missing(db_session: Session) -> None:
    """get() returns None when id does not exist."""
    repo = UserRepository(db_session)
    assert repo.get(9999) is None


def test_get_by_email_finds_correct_user(db_session: Session) -> None:
    """get_by_email filters correctly when multiple users exist."""
    repo = UserRepository(db_session)
    repo.add(_make_user(email="alice@example.com"))
    repo.add(_make_user(email="bob@example.com"))
    db_session.commit()
    db_session.expire_all()

    alice = repo.get_by_email("alice@example.com")
    assert alice is not None
    assert alice.email == "alice@example.com"


def test_get_by_email_returns_none(db_session: Session) -> None:
    """get_by_email returns None for an unknown email."""
    repo = UserRepository(db_session)
    repo.add(_make_user(email="alice@example.com"))
    db_session.commit()

    assert repo.get_by_email("nobody@example.com") is None


def test_email_exists(db_session: Session) -> None:
    """email_exists is True for registered emails, False otherwise."""
    repo = UserRepository(db_session)
    repo.add(_make_user(email="alice@example.com"))
    db_session.commit()

    assert repo.email_exists("alice@example.com") is True
    assert repo.email_exists("nobody@example.com") is False