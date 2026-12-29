

from datetime import datetime

import pytest
from sqlalchemy.orm import Session

from cpa.models.user import User
from cpa.security import hash_password
from cpa.services.auth_execptions import InvalidCredentialsError
from cpa.services.auth_service import login_user


def _make_user(db_session: Session, email: str = "test@example.com") -> User:
    """Helper: create a user in the DB for testing."""
    user = User(
        first_name="Test",
        last_name="User",
        email=email,
        hashed_password=hash_password("geheim123")
    )
    db_session.add(user)
    db_session.commit()
    return user



def test_login_user_successful(db_session: Session) -> None:
    """login_user returns a LoginSession for valid credentials."""
    # First, register a user
    user = _make_user(db_session)
    login_session = login_user(email=user.email, password="geheim123",session=db_session)

    assert login_session.user_id == user.id
    assert login_session.token is not None
    assert login_session.expires_at > datetime.now()


def test_login_user_invalid_credentials(db_session: Session) -> None:
    """login_user raises InvalidCredentialsError for wrong password."""
    user = _make_user(db_session)

    with pytest.raises(InvalidCredentialsError):
        login_user(email=user.email, password="wrongpassword", session=db_session)


def test_login_user_nonexistent_email(db_session: Session) -> None:
    """login_user raises InvalidCredentialsError for non-existent email."""
    with pytest.raises(InvalidCredentialsError):
        login_user(email="nonexistent@example.com", password="any_password", session=db_session)

    