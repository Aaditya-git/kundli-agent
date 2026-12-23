"""Vimshottari dasha: the 120-year cycle of planetary periods (BPHS ch. 46).

The first mahadasha belongs to the lord of the Moon's birth nakshatra. The
part of that nakshatra the Moon has already crossed counts as that dasha
already spent. Antardashas divide each mahadasha in the same order, starting
with the mahadasha lord, in proportion to each lord's years.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone

from .nakshatra import LORDS, nakshatra_of
from .timescale import calendar_from_jd

YEARS = {
    "ketu": 7, "venus": 20, "sun": 6, "moon": 10, "mars": 7,
    "rahu": 18, "jupiter": 16, "saturn": 19, "mercury": 17,
}
TOTAL_YEARS = 120
DEFAULT_YEAR_DAYS = 365.25


@dataclass(frozen=True)
class Period:
    lord: str
    start_jd: float
    end_jd: float
    level: int  # 1 mahadasha, 2 antardasha, 3 pratyantardasha
    sub: tuple["Period", ...] = field(default=(), repr=False)

    @property
    def start(self) -> datetime:
        return calendar_from_jd(self.start_jd).replace(tzinfo=timezone.utc)

    @property
    def end(self) -> datetime:
        return calendar_from_jd(self.end_jd).replace(tzinfo=timezone.utc)

    def contains(self, jd: float) -> bool:
        return self.start_jd <= jd < self.end_jd


def _sequence_from(lord: str) -> list[str]:
    i = LORDS.index(lord)
    return [LORDS[(i + k) % 9] for k in range(9)]


def _subdivide(lord: str, start_jd: float, length_days: float, level: int, depth: int):
    periods = []
    t = start_jd
    for sub_lord in _sequence_from(lord):
        days = length_days * YEARS[sub_lord] / TOTAL_YEARS
        sub = _subdivide(sub_lord, t, days, level + 1, depth) if level < depth else ()
        periods.append(Period(sub_lord, t, t + days, level, tuple(sub)))
        t += days
    return periods


def vimshottari(moon_longitude: float, birth_jd: float, depth: int = 3,
                year_days: float = DEFAULT_YEAR_DAYS) -> list[Period]:
    """The nine mahadashas from birth, with sub-periods down to `depth`.

    The first mahadasha starts at birth (its spent part is trimmed), so the
    timeline covers less than 120 years from birth.
    """
    if not 1 <= depth <= 3:
        raise ValueError("depth must be 1, 2 or 3")
    nak = nakshatra_of(moon_longitude)
    first = nak.lord
    cycle_start = birth_jd - nak.fraction * YEARS[first] * year_days
    out = []
    t = cycle_start
    for lord in _sequence_from(first):
        days = YEARS[lord] * year_days
        sub = _subdivide(lord, t, days, 2, depth) if depth >= 2 else []
        out.append(Period(lord, t, t + days, 1, tuple(sub)))
        t += days
    return [_trim(p, birth_jd) for p in out]


def _trim(p: Period, birth_jd: float) -> Period:
    if p.start_jd >= birth_jd:
        return p
    subs = tuple(_trim(s, birth_jd) for s in p.sub if s.end_jd > birth_jd)
    return Period(p.lord, birth_jd, p.end_jd, p.level, subs)


def running(periods: list[Period], jd: float) -> list[Period]:
    """The chain [mahadasha, antardasha, pratyantardasha] running at `jd`."""
    chain = []
    level = periods
    while level:
        found = next((p for p in level if p.contains(jd)), None)
        if found is None:
            break
        chain.append(found)
        level = list(found.sub)
    return chain


def balance_years(moon_longitude: float) -> tuple[str, float]:
    """Lord and remaining years of the dasha running at birth."""
    nak = nakshatra_of(moon_longitude)
    return nak.lord, (1 - nak.fraction) * YEARS[nak.lord]
