"""Running dasha: which grahas are in charge now, and what they bring.

BPHS: a dasha lord gives the results of the houses it rules and occupies,
good or bad according to its strength.
"""

from __future__ import annotations

from . import Fact
from .dignity import state
from .houses import combust
from .tables import SRC_DASHA, houses_ruled

LEVEL_NAMES = {1: ("mahadasha", "महादशा"), 2: ("antardasha", "अंतर्दशा"),
               3: ("pratyantardasha", "प्रत्यंतर्दशा")}


def evaluate(chart, at_jd_ut: float | None) -> list[Fact]:
    if at_jd_ut is None:
        return []
    facts = []
    for p in chart.running_dasha(at_jd_ut):
        name, term = LEVEL_NAMES[p.level]
        g = p.lord
        house = chart.house(g)
        ruled = houses_ruled(g, chart.lagna_rashi) if g not in ("rahu", "ketu") else ()
        strength = []
        if g not in ("rahu", "ketu"):
            gp = chart.grahas[g]
            s = state(g, gp.rashi, gp.degree_in_rashi)
            if s != "other":
                strength.append({"exalted": "exalted", "debilitated": "debilitated",
                                 "moolatrikona": "in its moolatrikona",
                                 "own": "in its own sign"}[s])
            if combust(chart, g):
                strength.append("combust")
        ruled_text = (f"rules house{'s' if len(ruled) > 1 else ''} {', '.join(map(str, ruled))}"
                      if ruled else "rules no house (a shadow graha acts for the lord of its sign)")
        facts.append(Fact(
            f"dasha.{name}", name, term,
            f"{name.capitalize()} of {g}, {p.start.date()} to {p.end.date()}. {g} sits in "
            f"house {house} and {ruled_text}"
            f"{'; it is ' + ', '.join(strength) if strength else ''}.",
            "A dasha lord brings forward the matters of the houses it rules and occupies, "
            "good when it is strong and well placed, difficult when it is weak or afflicted. "
            "The mahadasha sets the main theme; the antardasha and pratyantardasha set the "
            "shorter-term flavour within it.",
            "info", SRC_DASHA, houses=(house,) + ruled, grahas=(g,)))
    return facts
