
from datetime import UTC, datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from cpa.models.user import User
from cpa.repositories.login_session_repo import LoginSessionRepository
from cpa.security import hash_password


def _make_user(db_session: Session, email: str = "test@example.com", password: str = "password") -> User:
    """Helper: create a user in the DB for testing."""
    user = User(
        first_name="Test",
        last_name="User",
        email=email,
        hashed_password=hash_password(password)
    )
    db_session.add(user)
    db_session.commit()
    return user




def test_me_returns_401_if_not_logged_in(client: TestClient) -> None:
    """GET /auth/me returns 401 if no session token is provided."""
    response = client.get("/auth/me")
    assert response.status_code == 401


def test_me_returns_current_user(
    client: TestClient,
    db_session: Session,
) -> None:
    """GET /auth/me returns the currently logged-in user."""
    # First, create a user and log them in to get a session token
    user = _make_user(db_session)
    login_user = client.post("/auth/login", json={"email": user.email, "password": "password"})
    assert login_user.status_code == 200  

    # Now, use the token to access /auth/me
    response = client.get("/auth/me")
    assert response.status_code == 200
    body = response.json()
    assert body["email"] == user.email
    assert body["first_name"] == user.first_name    



def test_me_returns_401_if_session_token_invalid(
    client: TestClient,
    db_session: Session,
) -> None:
     """Fake token in the cookie → 401."""
     client.cookies.set("session_token", "totally-invalid-token")
     response = client.get("/auth/me")
     assert response.status_code == 401


def test_me_returns_401_if_session_token_expired(
    client: TestClient,
    db_session: Session,
) -> None:
    """GET /auth/me returns 401 if the session token is expired."""
    user = _make_user(db_session)
    login_session = client.post("/auth/login", json={"email": user.email, "password": "password"})
    assert login_session.status_code == 200

    token = login_session.cookies.get("session_token")
    session_repo = LoginSessionRepository(db_session)
    login_session = session_repo.find_by_token(token)
    assert login_session is not None
    login_session.expires_at = datetime(2020, 1, 1, tzinfo=UTC)
    db_session.commit()
    response = client.get("/auth/me")
    assert response.status_code == 401