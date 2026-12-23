"""Gochar: today's (or any date's) grahas measured against the birth chart.

Used for daily, monthly and yearly readings. Houses are counted from the
natal Moon, as Phaladeepika's gochara chapter does. Vedha (obstruction) is
not applied yet, so favourable transits are stated as tendencies.
"""

from __future__ import annotations

from . import Fact
from .tables import GOCHARA_GOOD, SRC_GOCHARA, SRC_TARABALA, TARAS, count_from
from ..chart import RASHIS
from ..grahas import GRAHAS, all_grahas
from ..nakshatra import nakshatra_of
from ..timescale import Moment

# How long a graha usually stays in one rashi: sets daily, monthly or yearly scope.
PACE = {
    "moon": "about 2.25 days", "sun": "about a month", "mercury": "about a month",
    "venus": "about a month", "mars": "about 1.5 months", "jupiter": "about a year",
    "saturn": "about 2.5 years", "rahu": "about 1.5 years", "ketu": "about 1.5 years",
}


def transit_grahas(chart, at_jd_ut: float):
    return all_grahas(Moment.from_jd_ut(at_jd_ut), getattr(chart, "node", "mean"))


def evaluate(chart, at_jd_ut: float) -> list[Fact]:
    now = transit_grahas(chart, at_jd_ut)
    natal_moon = chart.grahas["moon"].rashi
    facts = []
    for g in GRAHAS:
        t = now[g]
        from_moon = count_from(natal_moon, t.rashi)
        from_lagna = count_from(chart.lagna_rashi, t.rashi)
        good = from_moon in GOCHARA_GOOD[g]
        term = "चंद्रबल" if g == "moon" else "गोचर"
        facts.append(Fact(
            f"gochar.{g}", "chandrabala" if g == "moon" else "gochara", term,
            f"{g} is transiting {RASHIS[t.rashi][0]}{' (retrograde)' if t.retrograde and g not in ('rahu', 'ketu') else ''}: "
            f"house {from_moon} from the natal Moon and house {from_lagna} from the lagna. "
            f"It stays in a rashi for {PACE[g]}.",
            f"Phaladeepika counts {g}'s transit as favourable in houses "
            f"{', '.join(map(str, GOCHARA_GOOD[g]))} from the natal Moon; elsewhere it "
            f"brings strain in the matters of that house.",
            "strong" if good else "weak", SRC_GOCHARA,
            houses=(from_lagna,), grahas=(g,)))

    sat = count_from(natal_moon, now["saturn"].rashi)
    if sat in (12, 1, 2):
        phase = {12: "first (rising)", 1: "second (peak)", 2: "third (setting)"}[sat]
        facts.append(Fact(
            "gochar.sade_sati", "sade_sati", "साढ़े साती",
            f"Saturn is in the {sat}{'th' if sat == 12 else 'st' if sat == 1 else 'nd'} house "
            f"from the natal Moon: the {phase} phase of Sade Sati, about 2.5 years each.",
            "Saturn's transit over the 12th, 1st and 2nd from the Moon (Sade Sati) is "
            "unfavourable in gochara: a time of pressure, delay and hard work that "
            "rewards patience and discipline.",
            "weak", SRC_GOCHARA, houses=(count_from(chart.lagna_rashi, now["saturn"].rashi),),
            grahas=("saturn", "moon")))

    birth_nak = nakshatra_of(chart.grahas["moon"].longitude)
    day_nak = nakshatra_of(now["moon"].longitude)
    n = (day_nak.index - birth_nak.index) % 27
    key, term, kind = tara(birth_nak.index, day_nak.index)
    facts.append(Fact(
        "gochar.tarabala", "tarabala", f"तारा: {term}",
        f"Today's Moon is in {day_nak.key}, the {n + 1}{_suffix(n + 1)} nakshatra from the "
        f"birth nakshatra {birth_nak.key}: {key.replace('_', ' ')} tara.",
        "Sampat, kshema, sadhana, mitra and parama mitra taras favour the day; vipat, "
        "pratyak and naidhana call for care; janma tara is mixed.",
        {"good": "strong", "bad": "weak", "mixed": "mixed"}[kind], SRC_TARABALA,
        houses=(), grahas=("moon",)))
    return facts


def tara(birth_index: int, day_index: int) -> tuple[str, str, str]:
    """(key, Devanagari name, good/bad/mixed) of the day's nakshatra counted
    from the birth nakshatra, in cycles of nine."""
    return TARAS[((day_index - birth_index) % 27) % 9]


def _suffix(n: int) -> str:
    if 10 <= n % 100 <= 20:
        return "th"
    return {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")
