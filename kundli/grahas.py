"""The nine grahas in the sidereal (nirayana) zodiac.

Order follows the tradition: Surya, Chandra, Mangala, Budha, Guru, Shukra,
Shani, Rahu, Ketu.
"""

from __future__ import annotations

from dataclasses import dataclass

from . import moon, positions
from .ayanamsa import to_sidereal
from .timescale import Moment

GRAHAS = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu")
NODE_MODES = ("mean", "true")
_SPEED_STEP_DAYS = 0.25


@dataclass(frozen=True)
class Graha:
    key: str
    longitude: float  # sidereal, degrees 0 to 360
    latitude: float  # degrees
    speed: float  # sidereal degrees per day; negative means retrograde

    @property
    def rashi(self) -> int:
        """Sign index 0 (Mesha) to 11 (Meena)."""
        return int(self.longitude // 30)

    @property
    def degree_in_rashi(self) -> float:
        return self.longitude % 30.0

    @property
    def retrograde(self) -> bool:
        """Vakri. Rahu and Ketu move backward by nature and always count as vakri."""
        return self.key in ("rahu", "ketu") or self.speed < 0


def _tropical(key: str, m: Moment, node: str) -> tuple[float, float]:
    if key == "sun":
        p = positions.sun(m)
        return p.lon, p.lat
    if key == "moon":
        p = moon.moon(m)
        return p.lon, p.lat
    if key in ("rahu", "ketu"):
        lon = moon.mean_node(m) if node == "mean" else moon.true_node(m)
        if key == "ketu":
            lon = (lon + 180.0) % 360.0
        return lon, 0.0
    p = positions.planet(key, m)
    return p.lon, p.lat


def _sidereal(key: str, m: Moment, node: str) -> tuple[float, float]:
    lon, lat = _tropical(key, m, node)
    return to_sidereal(lon, m), lat


def graha(key: str, m: Moment, node: str = "mean") -> Graha:
    if key not in GRAHAS:
        raise ValueError(f"unknown graha {key!r}")
    if node not in NODE_MODES:
        raise ValueError(f"node must be one of {NODE_MODES}")
    lon, lat = _sidereal(key, m, node)
    before, _ = _sidereal(key, Moment.from_jd_tt(m.jd_tt - _SPEED_STEP_DAYS), node)
    after, _ = _sidereal(key, Moment.from_jd_tt(m.jd_tt + _SPEED_STEP_DAYS), node)
    delta = (after - before + 180.0) % 360.0 - 180.0
    return Graha(key, lon, lat, delta / (2 * _SPEED_STEP_DAYS))


def all_grahas(m: Moment, node: str = "mean") -> dict[str, Graha]:
    return {key: graha(key, m, node) for key in GRAHAS}
