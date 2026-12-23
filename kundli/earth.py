"""Earth orientation: nutation, obliquity of the ecliptic, sidereal time.

References: Meeus, Astronomical Algorithms, chapters 12 (sidereal time) and
22 (nutation and obliquity).
"""

from __future__ import annotations

import math

from .timescale import J2000, DAYS_PER_CENTURY, Moment


def _rad(deg: float) -> float:
    return math.radians(deg)


def nutation(m: Moment) -> tuple[float, float]:
    """Nutation in longitude and in obliquity (dpsi, deps), in degrees.

    Meeus's shortened series: within 0.5 arcsecond in longitude and
    0.1 arcsecond in obliquity.
    """
    t = m.t_centuries
    omega = _rad(125.04452 - 1934.136261 * t)
    sun_l = _rad(280.4665 + 36000.7698 * t)
    moon_l = _rad(218.3165 + 481267.8813 * t)
    dpsi = (-17.20 * math.sin(omega) - 1.32 * math.sin(2 * sun_l)
            - 0.23 * math.sin(2 * moon_l) + 0.21 * math.sin(2 * omega))
    deps = (9.20 * math.cos(omega) + 0.57 * math.cos(2 * sun_l)
            + 0.10 * math.cos(2 * moon_l) - 0.09 * math.cos(2 * omega))
    return dpsi / 3600.0, deps / 3600.0


def mean_obliquity(m: Moment) -> float:
    """Mean obliquity of the ecliptic in degrees (IAU 1980)."""
    t = m.t_centuries
    seconds = 84381.448 - 46.8150 * t - 0.00059 * t**2 + 0.001813 * t**3
    return seconds / 3600.0


def true_obliquity(m: Moment) -> float:
    return mean_obliquity(m) + nutation(m)[1]


def mean_sidereal_time(m: Moment) -> float:
    """Greenwich mean sidereal time in degrees (uses UT)."""
    d = m.jd_ut - J2000
    t = d / DAYS_PER_CENTURY
    theta = (280.46061837 + 360.98564736629 * d
             + 0.000387933 * t**2 - t**3 / 38710000.0)
    return theta % 360.0


def apparent_sidereal_time(m: Moment) -> float:
    """Greenwich apparent sidereal time in degrees."""
    dpsi, _ = nutation(m)
    eps = true_obliquity(m)
    return (mean_sidereal_time(m) + dpsi * math.cos(_rad(eps))) % 360.0
