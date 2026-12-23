"""Shared access to the JPL Horizons fixture."""

import json
from pathlib import Path

_FIXTURE = Path(__file__).parent / "fixtures" / "horizons.json"


def reference(body: str) -> list[dict]:
    return json.loads(_FIXTURE.read_text())["bodies"][body]


def angle_diff_arcsec(a: float, b: float) -> float:
    """Signed difference a - b in arcseconds, wrapped to +-180 degrees."""
    return ((a - b + 180.0) % 360.0 - 180.0) * 3600.0
