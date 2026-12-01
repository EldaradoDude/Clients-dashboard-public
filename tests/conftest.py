"""Shared pytest setup.

The tests run without ClickHouse. VIEWER_DB_URL is pointed at a scratch SQLite file before any
viewer module is imported, so the real users.db is never touched.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest

_SCRATCH_DIR = Path(tempfile.mkdtemp(prefix="viewer-tests-"))
os.environ["VIEWER_DB_URL"] = f"sqlite:///{(_SCRATCH_DIR / 'users.db').as_posix()}"

from viewer.config import QueryConfig  # noqa: E402  (after VIEWER_DB_URL is set)


@pytest.fixture
def cfg() -> QueryConfig:
    """A QueryConfig with a fixed one-hour period (2026-01-01 00:00 to 01:00 UTC) and no filters."""
    return QueryConfig(start="2026-01-01 00:00:00", end="2026-01-01 01:00:00")
