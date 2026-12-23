"""A complete birth chart: every fact the rule checker and the AI work from.

Same input, same output, always. Nothing here interprets the chart.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date, time

from . import ayanamsa
from .dasha import Period, running, vimshottari
from .grahas import GRAHAS, Graha, all_grahas
from .lagna import house_of, lagna
from .nakshatra import nakshatra_of
from .places import Place
from .timescale import Moment, moment_from_local
from .varga import is_vargottama, navamsa_rashi

RASHIS = (
    ("mesha", "मेष"), ("vrishabha", "वृषभ"), ("mithuna", "मिथुन"), ("karka", "कर्क"),
    ("simha", "सिंह"), ("kanya", "कन्या"), ("tula", "तुला"), ("vrishchika", "वृश्चिक"),
    ("dhanu", "धनु"), ("makara", "मकर"), ("kumbha", "कुंभ"), ("meena", "मीन"),
)


@dataclass(frozen=True)
class Chart:
    birth_date: date
    birth_time: time
    place: Place
    moment: Moment
    node: str
    ayanamsa: float
    lagna: float
    grahas: dict[str, Graha]
    dashas: list[Period]
    warnings: tuple[str, ...]

    @property
    def lagna_rashi(self) -> int:
        return int(self.lagna // 30)

    def house(self, key: str) -> int:
        return house_of(self.grahas[key].rashi, self.lagna_rashi)

    def occupants(self, house: int) -> list[str]:
        return [k for k in GRAHAS if self.house(k) == house]

    def running_dasha(self, jd_ut: float | None = None) -> list[Period]:
        return running(self.dashas, self.moment.jd_ut if jd_ut is None else jd_ut)

    def to_dict(self) -> dict:
        def point(lon: float) -> dict:
            nak = nakshatra_of(lon)
            return {
                "longitude": round(lon, 6),
                "rashi": RASHIS[int(lon // 30)][0],
                "rashi_index": int(lon // 30),
                "degree": round(lon % 30, 6),
                "dms": _dms(lon % 30),
                "nakshatra": nak.key,
                "pada": nak.pada,
                "nakshatra_lord": nak.lord,
                "navamsa": RASHIS[navamsa_rashi(lon)][0],
                "vargottama": is_vargottama(lon),
            }

        grahas = {}
        for key, g in self.grahas.items():
            grahas[key] = point(g.longitude) | {
                "house": self.house(key),
                "retrograde": g.retrograde,
                "speed": round(g.speed, 6),
                "latitude": round(g.latitude, 6),
            }
        return {
            "birth": {
                "date": self.birth_date.isoformat(),
                "time": self.birth_time.isoformat(timespec="minutes"),
                "tz": self.place.tz,
                "utc": self.moment.utc.isoformat(timespec="seconds"),
                "jd_ut": round(self.moment.jd_ut, 8),
            },
            "place": {
                "name": self.place.label,
                "latitude": self.place.latitude,
                "longitude": self.place.longitude,
            },
            "settings": {
                "ayanamsa": "lahiri",
                "ayanamsa_degrees": round(self.ayanamsa, 6),
                "houses": "whole_sign",
                "node": self.node,
                "zodiac": "sidereal",
            },
            "lagna": point(self.lagna),
            "grahas": grahas,
            "houses": [
                {"house": h, "rashi": RASHIS[(self.lagna_rashi + h - 1) % 12][0],
                 "occupants": self.occupants(h)}
                for h in range(1, 13)
            ],
            "dasha": {
                "running": [_period(p, children=False) for p in self.running_dasha()],
                "mahadashas": [_period(p) for p in self.dashas],
            },
            "warnings": list(self.warnings),
        }


def _dms(deg: float) -> str:
    # Truncate, never round: 29 deg 59' 59.9" must not print as 30 deg.
    total = int(deg * 3600)
    d, rem = divmod(total, 3600)
    m, s = divmod(rem, 60)
    return f"{d}°{m:02d}'{s:02d}\""


def _period(p: Period, children: bool = True) -> dict:
    out = {"lord": p.lord, "start": p.start.date().isoformat(), "end": p.end.date().isoformat()}
    if children and p.sub and p.level == 1:
        out["antardashas"] = [_period(s, children=False) for s in p.sub]
    return out


def local_time_warnings(d: date, place: Place) -> list[str]:
    """Flag birth times that may have been recorded in a local city time."""
    out = []
    if d.year < 1906:
        out.append("Indian Standard Time began in 1906. The birth time may be "
                   "local mean time; please confirm.")
    if place.state in ("Maharashtra", "Gujarat") and d.year < 1955:
        out.append("Bombay kept its own local time (UTC+4:51) until 1955. If the "
                   "birth time was noted in Bombay Time, the chart will shift; "
                   "please confirm.")
    if place.state == "West Bengal" and d.year < 1948:
        out.append("Calcutta kept its own local time (UTC+5:53) until 1948. If the "
                   "birth time was noted in Calcutta Time, the chart will shift; "
                   "please confirm.")
    return out


def build_chart(d: date, t: time, place: Place, node: str = "mean") -> Chart:
    m = moment_from_local(d, t, place.tz)
    grahas = all_grahas(m, node)
    lg = lagna(m, place.latitude, place.longitude)
    dashas = vimshottari(grahas["moon"].longitude, m.jd_ut)
    warnings = tuple(m.warnings) + tuple(local_time_warnings(d, place))
    return Chart(d, t, place, m, node, ayanamsa.lahiri_true(m), lg, grahas, dashas, warnings)
