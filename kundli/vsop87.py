"""Evaluate the truncated VSOP87D series for heliocentric planet positions.

Each coordinate is sum over alpha of T**alpha * sum(A * cos(B + C*T)), with T
in Julian millennia of TDB from J2000. TT is used for TDB; the two differ by
under 2 milliseconds.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from importlib import resources

TAU = 2 * math.pi


@lru_cache(maxsize=1)
def _data() -> dict:
    text = resources.files("kundli").joinpath("data/vsop87d.json").read_text()
    return json.loads(text)["planets"]


def _series(by_alpha, t: float) -> float:
    total = 0.0
    power = 1.0
    for terms in by_alpha:
        s = 0.0
        for a, b, c in terms:
            s += a * math.cos(b + c * t)
        total += s * power
        power *= t
    return total


def heliocentric(planet: str, t_millennia: float) -> tuple[float, float, float]:
    """Heliocentric (L, B, R): longitude and latitude in radians, radius in au.

    Referred to the dynamical ecliptic and equinox of date.
    """
    p = _data()[planet]
    L = _series(p["L"], t_millennia) % TAU
    B = _series(p["B"], t_millennia)
    R = _series(p["R"], t_millennia)
    return L, B, R


def planets() -> tuple[str, ...]:
    return tuple(_data())
