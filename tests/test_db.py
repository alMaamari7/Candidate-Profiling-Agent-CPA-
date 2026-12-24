"""Tests for database initialization."""

from __future__ import annotations

from sqlalchemy import create_engine, inspect
from sqlalchemy.engine import Engine


def test_init_db_creates_all_tables() -> None:
    """create_all creates the four core tables."""
    engine: Engine = create_engine("sqlite:///:memory:")

    # Import models so they register on Base.metadata
    import cpa.models  # noqa: F401
    from cpa.base import Base

    Base.metadata.create_all(engine)

    tables = set(inspect(engine).get_table_names())
    assert {"users", "sources", "extractions", "agent_runs"}.issubset(tables)