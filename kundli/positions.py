"""Apparent geocentric positions of the Sun and planets.

Tropical (sayana) ecliptic longitude and latitude, referred to the true
equinox and ecliptic of date. Sidereal (nirayana) conversion happens in
`ayanamsa`.

Method: Meeus, Astronomical Algorithms, chapters 23, 25 and 33, using our
truncated VSOP87D series.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from . import vsop87
from .earth import nutation
from .timescale import Moment

ARCSEC = 1 / 3600.0
LIGHT_DAYS_PER_AU = 0.0057755183


@dataclass(frozen=True)
class EclipticPosition:
    lon: float  # degrees, 0 to 360
    lat: float  # degrees
    dist_au: float


def _fk5(lon: float, lat: float, t: float) -> tuple[float, float]:
    """Correction from the VSOP87 dynamical frame to FK5 (Meeus 32.3)."""
    lp = math.radians(lon - 1.397 * t - 0.00031 * t * t)
    dlon = -0.09033 + 0.03916 * (math.cos(lp) + math.sin(lp)) * math.tan(math.radians(lat))
    dlat = 0.03916 * (math.cos(lp) - math.sin(lp))
    return lon + dlon * ARCSEC, lat + dlat * ARCSEC


def sun(m: Moment) -> EclipticPosition:
    """Apparent geocentric Sun."""
    L, B, R = vsop87.heliocentric("earth", m.t_millennia)
    lon = (math.degrees(L) + 180.0) % 360.0
    lat = -math.degrees(B)
    lon, lat = _fk5(lon, lat, m.t_centuries)
    dpsi, _ = nutation(m)
    aberration = -20.4898 * ARCSEC / R
    return EclipticPosition((lon + dpsi + aberration) % 360.0, lat, R)
