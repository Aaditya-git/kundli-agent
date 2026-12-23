"""Lahiri (Chitrapaksha) ayanamsa.

The ayanamsa is the angle between the tropical zodiac (from the moving
equinox) and the sidereal zodiac (fixed against the stars). Lahiri is the
standard adopted by the Indian Calendar Reform Committee (1956) and used by
the Rashtriya Panchang.

Definition: 23.245524743 degrees at JD 2435553.5 (1956 March 21, 0h TT),
mean equinox, carried forward by the IAU 1976 general precession in
longitude. This puts Chitra (Spica) at about 179 deg 59', the start of Tula.
"""

from __future__ import annotations

from .earth import nutation
from .timescale import J2000, DAYS_PER_CENTURY, Moment

_T0 = 2435553.5
_AYANAMSA_T0 = 23.245524743


def _precession(t: float) -> float:
    """General precession in longitude from J2000, degrees (IAU 1976)."""
    return (5029.0966 * t + 1.11113 * t * t - 0.000006 * t**3) / 3600.0


def lahiri_mean(m: Moment) -> float:
    """Lahiri ayanamsa measured from the mean equinox of date, degrees."""
    t = m.t_centuries
    t0 = (_T0 - J2000) / DAYS_PER_CENTURY
    return _AYANAMSA_T0 + _precession(t) - _precession(t0)


def lahiri_true(m: Moment) -> float:
    """Lahiri ayanamsa from the true equinox of date (includes nutation).

    Subtract this from apparent tropical longitudes, which are also referred
    to the true equinox; nutation then cancels, as in Indian ephemerides.
    """
    return lahiri_mean(m) + nutation(m)[0]


def to_sidereal(tropical_lon: float, m: Moment) -> float:
    return (tropical_lon - lahiri_true(m)) % 360.0
