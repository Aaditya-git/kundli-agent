"""Lagna (ascendant), the meridian point, and whole-sign houses.

The lagna is the point of the ecliptic rising on the eastern horizon at the
birth place. It moves through all 12 rashis in a day, about one rashi every
two hours, so birth time and place matter most here.
"""

from __future__ import annotations

import math

from .ayanamsa import to_sidereal
from .earth import apparent_sidereal_time, true_obliquity
from .timescale import Moment


def local_sidereal_time(m: Moment, longitude_east: float) -> float:
    """Local apparent sidereal time in degrees."""
    return (apparent_sidereal_time(m) + longitude_east) % 360.0


def ascendant_tropical(m: Moment, latitude: float, longitude_east: float) -> float:
    """Tropical ecliptic longitude of the ascendant, degrees."""
    if not -66.0 < latitude < 66.0:
        raise ValueError("the ascendant is undefined near the polar circles")
    theta = math.radians(local_sidereal_time(m, longitude_east))
    eps = math.radians(true_obliquity(m))
    phi = math.radians(latitude)
    asc = math.atan2(math.cos(theta),
                     -(math.sin(theta) * math.cos(eps) + math.tan(phi) * math.sin(eps)))
    return math.degrees(asc) % 360.0


def midheaven_tropical(m: Moment, longitude_east: float) -> float:
    """Tropical longitude of the meridian (MC), degrees."""
    theta = math.radians(local_sidereal_time(m, longitude_east))
    eps = math.radians(true_obliquity(m))
    mc = math.atan2(math.sin(theta), math.cos(theta) * math.cos(eps))
    return math.degrees(mc) % 360.0


def lagna(m: Moment, latitude: float, longitude_east: float) -> float:
    """Sidereal (Lahiri) lagna longitude, degrees."""
    return to_sidereal(ascendant_tropical(m, latitude, longitude_east), m)


def house_of(rashi: int, lagna_rashi: int) -> int:
    """Whole-sign house (1 to 12) of a rashi, counted from the lagna rashi."""
    return (rashi - lagna_rashi) % 12 + 1


def rashi_of_house(house: int, lagna_rashi: int) -> int:
    """Rashi index (0 to 11) occupying a whole-sign house (1 to 12)."""
    if not 1 <= house <= 12:
        raise ValueError("house must be 1 to 12")
    return (lagna_rashi + house - 1) % 12
