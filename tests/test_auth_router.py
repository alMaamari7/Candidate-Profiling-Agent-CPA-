"""Tests for the auth router (HTTP layer)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from cpa.db import get_session
from cpa.main import app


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


def _payload(email: str = "alice@example.com") -> dict[str, str]:
    return {
        "email": email,
        "first_name": "Alice",
        "last_name": "Example",
        "password": "geheim123",
        "repeat_password": "geheim123",
    }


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

def test_register_password_mismatch_returns_400(client: TestClient) -> None:
    """Password and repeat_password mismatch → 400 via global handler."""
    bad = _payload() | {"repeat_password": "different"}
    response = client.post("/auth/register", json=bad)

    assert response.status_code == 400
    assert "detail" in response.json()