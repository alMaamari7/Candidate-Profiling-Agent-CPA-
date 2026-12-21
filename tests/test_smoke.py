"""Smoke test: verify that the cpa package is importable."""

import cpa


def test_cpa_importable() -> None:
    """The package must be importable after uv sync."""
    assert cpa.__name__ == "cpa"