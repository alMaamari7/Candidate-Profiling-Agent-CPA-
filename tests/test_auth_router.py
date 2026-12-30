"""Tests for the auth router (HTTP layer)."""

from __future__ import annotations

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from cpa.models.user import User
from cpa.security import hash_password


def _payload(email: str = "alice@example.com") -> dict[str, str]:
    return {
        "email": email,
        "first_name": "Alice",
        "last_name": "Example",
        "password": "geheim123",
    }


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


def test_register_returns_201(client: TestClient) -> None:
    """Valid payload → 201 + user data in the response."""
    response = client.post("/auth/register", json=_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "alice@example.com"
    assert body["first_name"] == "Alice"
    assert body["last_name"] == "Example"
    assert "id" in body


def test_register_response_does_not_leak_password(client: TestClient) -> None:
    """Response must not expose password or hashed_password."""
    response = client.post("/auth/register", json=_payload())
    body = response.json()

    assert "password" not in body
    assert "hashed_password" not in body


def test_register_duplicate_returns_409(client: TestClient) -> None:
    """Registering an existing email → 409 via global handler."""
    client.post("/auth/register", json=_payload())
    response = client.post("/auth/register", json=_payload())

    assert response.status_code == 409
    assert "detail" in response.json()


def test_register_invalid_email_returns_422(client: TestClient) -> None:
    """Malformed email → 422 from Pydantic validation."""
    bad = _payload() | {"email": "not-an-email"}
    response = client.post("/auth/register", json=bad)

    assert response.status_code == 422

def test_register_logs_in_user(
    client: TestClient,
    db_session: Session,
) -> None:
    """After registration, the user is logged in (cookie set)."""
    response = client.post(
        "/auth/register",
        json={
            "email": "alice@example.com",
            "first_name": "Alice",
            "last_name": "Example",
            "password": "geheim123",
        },
    )

    assert response.status_code == 201
    assert "session_token" in response.cookies               # ← Cookie da
    assert response.cookies["session_token"] != ""

    # Und: der User ist sofort eingeloggt
    me_response = client.get("/auth/me")
    print(me_response.json())
    assert me_response.status_code == 200
    assert me_response.json()["email"] == "alice@example.com"


def test_login_returns_200_and_sets_cookie(
    client: TestClient,
    db_session: Session,
) -> None:
    """Valid credentials → 200 + session cookie set."""
    user = _make_user(db_session, email="alice@example.com")
    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "geheim123"},
    )

    assert response.status_code == 200
    assert response.cookies["session_token"] != ""


def test_login_invalid_credentials_returns_401(
    client: TestClient,
    db_session: Session,
) -> None:
    """Wrong password → 401."""
    user = _make_user(db_session, email="alice@example.com")
    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "wrongpassword"},
    )

    assert response.status_code == 401


def test_login_unknown_email_returns_401(client: TestClient) -> None:
    """Unknown email → 401 (same response as wrong password — no enumeration leak)."""
    response = client.post(
        "/auth/login",
        json={"email": "nobody@example.com", "password": "geheim123"},
    )

    assert response.status_code == 401


def test_login_does_not_leak_password(
    client: TestClient,
    db_session: Session,
) -> None:
    """Login response must not include password or hashed_password."""
    user = _make_user(db_session, email="alice@example.com")
    response = client.post(
        "/auth/login",
        json={"email": user.email, "password": "geheim123"},
    )

    body = response.json()
    assert "password" not in body
    assert "hashed_password" not in body