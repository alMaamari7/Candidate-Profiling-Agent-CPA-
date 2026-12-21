"""Tests for cpa.config: settings loading and type coercion."""

import pytest

from cpa.config import get_settings


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """Without env vars, Settings falls back to its default values."""
    # Arrange: clear cached instance + ensure no CPA_* vars are set
    get_settings.cache_clear()
    monkeypatch.delenv("CPA_DEBUG", raising=False)
    monkeypatch.delenv("CPA_DATABASE_URL", raising=False)
    monkeypatch.delenv("CPA_SECRET_KEY", raising=False)

    # Act
    settings = get_settings()

    # Assert
    assert settings.debug is False
    assert settings.database_url == "sqlite:///./cpa.db"
    assert settings.secret_key == "dev-secret-change-me"


def test_settings_reads_env(monkeypatch: pytest.MonkeyPatch) -> None:
    """CPA_DEBUG='true' is parsed into a real bool, not a string."""
    # Arrange
    get_settings.cache_clear()
    monkeypatch.setenv("CPA_DEBUG", "true")

    # Act
    settings = get_settings()

    # Assert
    assert settings.debug is True
    assert isinstance(settings.debug, bool)


def test_settings_parses_bool_false(monkeypatch: pytest.MonkeyPatch) -> None:
    """CPA_DEBUG='false' becomes False, not a truthy non-empty string."""
    # Arrange
    get_settings.cache_clear()
    monkeypatch.setenv("CPA_DEBUG", "false")

    # Act
    settings = get_settings()

    # Assert
    assert settings.debug is False