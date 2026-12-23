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


PLANETS = ("mercury", "venus", "mars", "jupiter", "saturn")


def _aberration(lon: float, lat: float, sun_true_lon: float, t: float) -> tuple[float, float]:
    """Annual aberration in ecliptic coordinates (Meeus 23.2), degrees."""
    kappa = 20.49552 * ARCSEC
    e = 0.016708634 - 0.000042037 * t - 0.0000001267 * t * t
    pi = math.radians(102.93735 + 1.71946 * t + 0.00046 * t * t)
    lam, beta, sun_l = math.radians(lon), math.radians(lat), math.radians(sun_true_lon)
    dlon = (-kappa * math.cos(sun_l - lam) + e * kappa * math.cos(pi - lam)) / math.cos(beta)
    dlat = -kappa * math.sin(beta) * (math.sin(sun_l - lam) - e * math.sin(pi - lam))
    return dlon, dlat


def planet(name: str, m: Moment) -> EclipticPosition:
    """Apparent geocentric position of Mercury, Venus, Mars, Jupiter or Saturn."""
    if name not in PLANETS:
        raise ValueError(f"unknown planet {name!r}")
    t_mil = m.t_millennia
    L0, B0, R0 = vsop87.heliocentric("earth", t_mil)
    ex = R0 * math.cos(B0) * math.cos(L0)
    ey = R0 * math.cos(B0) * math.sin(L0)
    ez = R0 * math.sin(B0)

    tau = 0.0
    for _ in range(3):  # light-time iteration converges in 2 to 3 steps
        L, B, R = vsop87.heliocentric(name, t_mil - tau / 365250.0)
        x = R * math.cos(B) * math.cos(L) - ex
        y = R * math.cos(B) * math.sin(L) - ey
        z = R * math.sin(B) - ez
        dist = math.sqrt(x * x + y * y + z * z)
        tau = LIGHT_DAYS_PER_AU * dist

    lon = math.degrees(math.atan2(y, x)) % 360.0
    lat = math.degrees(math.atan2(z, math.sqrt(x * x + y * y)))
    t = m.t_centuries
    lon, lat = _fk5(lon, lat, t)
    sun_true = (math.degrees(L0) + 180.0) % 360.0
    dlon, dlat = _aberration(lon, lat, sun_true, t)
    dpsi, _ = nutation(m)
    return EclipticPosition((lon + dlon + dpsi) % 360.0, lat + dlat, dist)
