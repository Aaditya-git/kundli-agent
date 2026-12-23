"""Apparent geocentric Moon and the lunar nodes (Rahu and Ketu).

Meeus, Astronomical Algorithms, chapter 47: the main periodic terms of the
ELP-2000/82 lunar theory (Chapront). About 10 arcseconds in longitude.
"""

from __future__ import annotations

import math

from .earth import nutation
from .positions import EclipticPosition
from .timescale import Moment

# Table 47.A: multiples of D, M, M', F; longitude (1e-6 deg); distance (1e-3 km).
_LON_DIST = (
    (0, 0, 1, 0, 6288774, -20905355),
    (2, 0, -1, 0, 1274027, -3699111),
    (2, 0, 0, 0, 658314, -2955968),
    (0, 0, 2, 0, 213618, -569925),
    (0, 1, 0, 0, -185116, 48888),
    (0, 0, 0, 2, -114332, -3149),
    (2, 0, -2, 0, 58793, 246158),
    (2, -1, -1, 0, 57066, -152138),
    (2, 0, 1, 0, 53322, -170733),
    (2, -1, 0, 0, 45758, -204586),
    (0, 1, -1, 0, -40923, -129620),
    (1, 0, 0, 0, -34720, 108743),
    (0, 1, 1, 0, -30383, 104755),
    (2, 0, 0, -2, 15327, 10321),
    (0, 0, 1, 2, -12528, 0),
    (0, 0, 1, -2, 10980, 79661),
    (4, 0, -1, 0, 10675, -34782),
    (0, 0, 3, 0, 10034, -23210),
    (4, 0, -2, 0, 8548, -21636),
    (2, 1, -1, 0, -7888, 24208),
    (2, 1, 0, 0, -6766, 30824),
    (1, 0, -1, 0, -5163, -8379),
    (1, 1, 0, 0, 4987, -16675),
    (2, -1, 1, 0, 4036, -12831),
    (2, 0, 2, 0, 3994, -10445),
    (4, 0, 0, 0, 3861, -11650),
    (2, 0, -3, 0, 3665, 14403),
    (0, 1, -2, 0, -2689, -7003),
    (2, 0, -1, 2, -2602, 0),
    (2, -1, -2, 0, 2390, 10056),
    (1, 0, 1, 0, -2348, 6322),
    (2, -2, 0, 0, 2236, -9884),
    (0, 1, 2, 0, -2120, 5751),
    (0, 2, 0, 0, -2069, 0),
    (2, -2, -1, 0, 2048, -4950),
    (2, 0, 1, -2, -1773, 4130),
    (2, 0, 0, 2, -1595, 0),
    (4, -1, -1, 0, 1215, -3958),
    (0, 0, 2, 2, -1110, 0),
    (3, 0, -1, 0, -892, 3258),
    (2, 1, 1, 0, -810, 2616),
    (4, -1, -2, 0, 759, -1897),
    (0, 2, -1, 0, -713, -2117),
    (2, 2, -1, 0, -700, 2354),
    (2, 1, -2, 0, 691, 0),
    (2, -1, 0, -2, 596, 0),
    (4, 0, 1, 0, 549, -1423),
    (0, 0, 4, 0, 537, -1117),
    (4, -1, 0, 0, 520, -1571),
    (1, 0, -2, 0, -487, -1739),
    (2, 1, 0, -2, -399, 0),
    (0, 0, 2, -2, -381, -4421),
    (1, 1, 1, 0, 351, 0),
    (3, 0, -2, 0, -340, 0),
    (4, 0, -3, 0, 330, 0),
    (2, -1, 2, 0, 327, 0),
    (0, 2, 1, 0, -323, 1165),
    (1, 1, -1, 0, 299, 0),
    (2, 0, 3, 0, 294, 0),
    (2, 0, -1, -2, 0, 8752),
)

# Table 47.B: multiples of D, M, M', F; latitude (1e-6 deg).
_LAT = (
    (0, 0, 0, 1, 5128122), (0, 0, 1, 1, 280602), (0, 0, 1, -1, 277693),
    (2, 0, 0, -1, 173237), (2, 0, -1, 1, 55413), (2, 0, -1, -1, 46271),
    (2, 0, 0, 1, 32573), (0, 0, 2, 1, 17198), (2, 0, 1, -1, 9266),
    (0, 0, 2, -1, 8822), (2, -1, 0, -1, 8216), (2, 0, -2, -1, 4324),
    (2, 0, 1, 1, 4200), (2, 1, 0, -1, -3359), (2, -1, -1, 1, 2463),
    (2, -1, 0, 1, 2211), (2, -1, -1, -1, 2065), (0, 1, -1, -1, -1870),
    (4, 0, -1, -1, 1828), (0, 1, 0, 1, -1794), (0, 0, 0, 3, -1749),
    (0, 1, -1, 1, -1565), (1, 0, 0, 1, -1491), (0, 1, 1, 1, -1475),
    (0, 1, 1, -1, -1410), (0, 1, 0, -1, -1344), (1, 0, 0, -1, -1335),
    (0, 0, 3, 1, 1107), (4, 0, 0, -1, 1021), (4, 0, -1, 1, 833),
    (0, 0, 1, -3, 777), (4, 0, -2, 1, 671), (2, 0, 0, -3, 607),
    (2, 0, 2, -1, 596), (2, -1, 1, -1, 491), (2, 0, -2, 1, -451),
    (0, 0, 3, -1, 439), (2, 0, 2, 1, 422), (2, 0, -3, -1, 421),
    (2, 1, -1, 1, -366), (2, 1, 0, 1, -351), (4, 0, 0, 1, 331),
    (2, -1, 1, 1, 315), (2, -2, 0, -1, 302), (0, 0, 1, 3, -283),
    (2, 1, 1, -1, -229), (1, 1, 0, -1, 223), (1, 1, 0, 1, 223),
    (0, 1, -2, -1, -220), (2, 1, -1, -1, -220), (1, 0, 1, 1, -185),
    (2, -1, -2, -1, 181), (0, 1, 2, 1, -177), (4, 0, -2, -1, 176),
    (4, -1, -1, -1, 166), (1, 0, 1, -1, -164), (4, 0, 1, -1, 132),
    (1, 0, -1, -1, -119), (4, -1, 0, -1, 115), (2, -2, 0, 1, 107),
)


def _arguments(t: float) -> tuple[float, float, float, float, float]:
    """Mean longitude L', elongation D, Sun anomaly M, Moon anomaly M', F."""
    lp = (218.3164477 + 481267.88123421 * t - 0.0015786 * t**2
          + t**3 / 538841 - t**4 / 65194000)
    d = (297.8501921 + 445267.1114034 * t - 0.0018819 * t**2
         + t**3 / 545868 - t**4 / 113065000)
    m = 357.5291092 + 35999.0502909 * t - 0.0001536 * t**2 + t**3 / 24490000
    mp = (134.9633964 + 477198.8675055 * t + 0.0087414 * t**2
          + t**3 / 69699 - t**4 / 14712000)
    f = (93.2720950 + 483202.0175233 * t - 0.0036539 * t**2
         - t**3 / 3526000 + t**4 / 863310000)
    return lp, d, m, mp, f


def geometric(m: Moment) -> EclipticPosition:
    """Moon referred to the mean equinox of date (no nutation)."""
    t = m.t_centuries
    lp, d, ma, mp, f = _arguments(t)
    e = 1 - 0.002516 * t - 0.0000074 * t * t
    a1 = math.radians(119.75 + 131.849 * t)
    a2 = math.radians(53.09 + 479264.290 * t)
    a3 = math.radians(313.45 + 481266.484 * t)
    D, M, Mp, F, Lp = (math.radians(x) for x in (d, ma, mp, f, lp))

    sl = sr = sb = 0.0
    for cd, cm, cmp, cf, lon_c, dist_c in _LON_DIST:
        arg = cd * D + cm * M + cmp * Mp + cf * F
        scale = e ** abs(cm)
        sl += lon_c * scale * math.sin(arg)
        sr += dist_c * scale * math.cos(arg)
    for cd, cm, cmp, cf, lat_c in _LAT:
        arg = cd * D + cm * M + cmp * Mp + cf * F
        sb += lat_c * e ** abs(cm) * math.sin(arg)

    sl += 3958 * math.sin(a1) + 1962 * math.sin(Lp - F) + 318 * math.sin(a2)
    sb += (-2235 * math.sin(Lp) + 382 * math.sin(a3) + 175 * math.sin(a1 - F)
           + 175 * math.sin(a1 + F) + 127 * math.sin(Lp - Mp) - 115 * math.sin(Lp + Mp))

    lon = (lp + sl / 1e6) % 360.0
    lat = sb / 1e6
    dist_km = 385000.56 + sr / 1000.0
    return EclipticPosition(lon, lat, dist_km / 149597870.7)


def moon(m: Moment) -> EclipticPosition:
    """Apparent geocentric Moon (true equinox of date)."""
    g = geometric(m)
    dpsi, _ = nutation(m)
    return EclipticPosition((g.lon + dpsi) % 360.0, g.lat, g.dist_au)


def mean_node(m: Moment) -> float:
    """Longitude of the Moon's mean ascending node (Rahu), degrees.

    Referred to the true equinox of date, so nutation is added, matching the
    frame of the other grahas.
    """
    t = m.t_centuries
    omega = (125.0445479 - 1934.1362891 * t + 0.0020754 * t**2
             + t**3 / 467441 - t**4 / 60616000)
    return (omega + nutation(m)[0]) % 360.0


def true_node(m: Moment) -> float:
    """Longitude of the Moon's true ascending node, degrees (Meeus ch. 47)."""
    t = m.t_centuries
    _, d, ma, mp, f = _arguments(t)
    D, M, Mp, F = (math.radians(x) for x in (d, ma, mp, f))
    correction = (-1.4979 * math.sin(2 * (D - F)) - 0.1500 * math.sin(M)
                  - 0.1226 * math.sin(2 * D) + 0.1176 * math.sin(2 * F)
                  - 0.0801 * math.sin(2 * (Mp - F)))
    return (mean_node(m) + correction) % 360.0
