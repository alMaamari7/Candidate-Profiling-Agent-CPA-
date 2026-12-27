
import pytest
from sqlalchemy.orm import Session

from cpa.repositories.user_repo import UserRepository
from cpa.schemas import UserCreateRequest
from cpa.services.auth_execptions import EmailAlreadyExistsError
from cpa.services.auth_service import register_user


def _make_payload(email: str = "test@example.com") -> UserCreateRequest:
    """Helper: build a UserCreate payload (plain password)."""
    return UserCreateRequest(
        email=email,
        first_name="Test",
        last_name="User",
        password="geheim123",
        repeat_password="geheim123"
    )


def test_register_user_creates_user(db_session: Session) -> None:
    """register_user creates a new user in the DB."""
    payload = _make_payload(email="test@example.com")
    user = register_user(payload, db_session)

    assert user.id is not None
    assert user.email == "test@example.com"
    assert user.first_name == "Test"
    assert user.last_name == "User"

    repo = UserRepository(db_session)
    assert repo.get_by_email("test@example.com") is not None



def test_register_user_rejects_duplicate_email(db_session: Session) -> None:
    """register_user raises EmailAlreadyExistsError for duplicate email."""
    payload = _make_payload(email="test@example.com")
    register_user(payload, db_session)

    # Try to register the same user again
    with pytest.raises(EmailAlreadyExistsError):
        register_user(payload, db_session)