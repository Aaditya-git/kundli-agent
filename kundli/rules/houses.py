"""Houses: lords and where they sit, aspects, combustion, yogakaraka,
natural benefics and malefics."""

from __future__ import annotations

from . import Fact
from .tables import (
    BHAVA_SIGNIFICATIONS,
    COMBUSTION,
    DUSTHANA,
    GRAHAS7,
    KENDRA,
    SPECIAL_ASPECTS,
    SRC_BHAVA,
    SRC_COMBUSTION,
    SRC_DRISHTI,
    SRC_GRAHA_NATURE,
    SRC_YOGAKARAKA,
    TRIKONA,
    houses_ruled,
    lord_of_house,
)
from ..chart import RASHIS


def is_waxing_moon(chart) -> bool:
    elong = (chart.grahas["moon"].longitude - chart.grahas["sun"].longitude) % 360
    return elong < 180


def nature(chart, graha: str) -> str:
    """'benefic' or 'malefic' by nature (BPHS): Jupiter and Venus are benefics;
    the Moon when waxing; Mercury unless joined by a malefic. Sun, Mars, Saturn,
    Rahu and Ketu are malefics."""
    if graha in ("jupiter", "venus"):
        return "benefic"
    if graha == "moon":
        return "benefic" if is_waxing_moon(chart) else "malefic"
    if graha == "mercury":
        with_malefic = any(
            chart.grahas[o].rashi == chart.grahas["mercury"].rashi
            for o in ("sun", "mars", "saturn", "rahu", "ketu"))
        return "malefic" if with_malefic else "benefic"
    return "malefic"


def aspected_houses(chart, graha: str) -> tuple[int, ...]:
    """Houses a graha aspects: the 7th from it, plus special aspects for Mars,
    Jupiter and Saturn. Rahu and Ketu are left out: the texts differ."""
    if graha not in GRAHAS7:
        return ()
    own = chart.house(graha)
    steps = (7,) + SPECIAL_ASPECTS.get(graha, ())
    return tuple(sorted((own + s - 2) % 12 + 1 for s in steps))


def combust(chart, graha: str) -> bool:
    if graha not in COMBUSTION:
        return False
    direct, retro = COMBUSTION[graha]
    g = chart.grahas[graha]
    limit = retro if g.retrograde else direct
    gap = abs((g.longitude - chart.grahas["sun"].longitude + 180) % 360 - 180)
    return gap < limit


def _placement_kind(house: int) -> str:
    if house in KENDRA and house in TRIKONA:
        return "kendra and trikona"
    if house in KENDRA:
        return "kendra"
    if house in TRIKONA:
        return "trikona"
    if house in DUSTHANA:
        return "dusthana"
    return "other"


def evaluate(chart) -> list[Fact]:
    facts: list[Fact] = []
    lr = chart.lagna_rashi

    for h in range(1, 13):
        rashi_key = RASHIS[(lr + h - 1) % 12][0]
        lord = lord_of_house(h, lr)
        placed = chart.house(lord)
        kind = _placement_kind(placed)
        occupants = chart.occupants(h)
        if kind in ("kendra", "trikona", "kendra and trikona"):
            meaning, effect = ("A house lord placed in a kendra or trikona supports and "
                               "strengthens the matters of the house it rules."), "strong"
        elif kind == "dusthana":
            meaning, effect = ("A house lord placed in the 6th, 8th or 12th weakens the "
                               "matters of the house it rules, unless other rules cancel it."), "weak"
        else:
            meaning, effect = ("The matters of the house are coloured by the house where "
                               "its lord sits."), "mixed"
        if h == 1 and placed in DUSTHANA:
            meaning += " The lagna lord in a dusthana tends to bring struggle for the self."
        facts.append(Fact(
            f"lord.{h}", "bhava_lord", "भावेश",
            f"House {h} ({rashi_key}; {BHAVA_SIGNIFICATIONS[h]}) is ruled by {lord}, "
            f"placed in house {placed} ({kind}). Occupants of house {h}: "
            f"{', '.join(occupants) if occupants else 'none'}.",
            meaning, effect, SRC_BHAVA, houses=(h, placed), grahas=(lord,)))

    for g in GRAHAS7:
        targets = aspected_houses(chart, g)
        kind = nature(chart, g)
        for t in targets:
            on = chart.occupants(t)
            facts.append(Fact(
                f"drishti.{g}.{t}", "drishti", "दृष्टि",
                f"{g} (a natural {kind}) in house {chart.house(g)} aspects house {t}"
                f"{' and ' + ', '.join(on) + ' there' if on else ''}.",
                "A benefic's aspect protects and supports the house and grahas it falls "
                "on; a malefic's aspect afflicts them.",
                "strong" if kind == "benefic" else "weak",
                SRC_DRISHTI, houses=(t,), grahas=(g,) + tuple(on)))

    for g in COMBUSTION:
        if combust(chart, g):
            gap = abs((chart.grahas[g].longitude - chart.grahas["sun"].longitude + 180) % 360 - 180)
            facts.append(Fact(
                f"asta.{g}", "asta", "अस्त",
                f"{g} is combust: {gap:.1f} deg from the Sun.",
                "A combust graha loses strength; the matters it signifies and rules are "
                "weakened.", "weak", SRC_COMBUSTION,
                houses=(chart.house(g),) + houses_ruled(g, lr), grahas=(g, "sun")))

    for g in GRAHAS7:
        ruled = houses_ruled(g, lr)
        kendras = [h for h in ruled if h in KENDRA and h != 1]
        trikonas = [h for h in ruled if h in TRIKONA and h != 1]
        if kendras and trikonas:
            facts.append(Fact(
                f"yogakaraka.{g}", "yogakaraka", "योगकारक",
                f"{g} rules houses {kendras[0]} (kendra) and {trikonas[0]} (trikona) for "
                f"this lagna, so it is the yogakaraka.",
                "The yogakaraka is the most beneficial graha for the lagna; its dasha and "
                "strength matter greatly for success.",
                "strong", SRC_YOGAKARAKA, houses=ruled, grahas=(g,)))

    waxing = is_waxing_moon(chart)
    facts.append(Fact(
        "paksha", "paksha", "शुक्ल पक्ष" if waxing else "कृष्ण पक्ष",
        f"The Moon is {'waxing (shukla paksha)' if waxing else 'waning (krishna paksha)'} "
        f"at birth.",
        "A waxing Moon counts as a benefic and a waning Moon as a malefic.",
        "strong" if waxing else "weak", SRC_GRAHA_NATURE,
        houses=(chart.house("moon"),), grahas=("moon",)))
    return facts
