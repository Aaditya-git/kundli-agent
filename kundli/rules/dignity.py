"""Graha dignity: exalted, moolatrikona, own sign, friend or enemy sign,
debilitated, and cancellation of debilitation (neecha bhanga)."""

from __future__ import annotations

from . import Fact
from .tables import (
    EXALTATION,
    GRAHAS7,
    KENDRA,
    MOOLATRIKONA,
    NATURAL_FRIENDS,
    OWN_SIGNS,
    PARTIAL_EXALTATION,
    SIGN_LORD,
    SRC_FRIENDSHIP,
    SRC_GRAHA_NATURE,
    SRC_NEECHA_BHANGA,
    count_from,
    debilitation,
)
from ..chart import RASHIS

RELATION_NAMES = {
    "great_friend": ("अधिमित्र", "great friend"),
    "friend": ("मित्र", "friend"),
    "neutral": ("सम", "neutral"),
    "enemy": ("शत्रु", "enemy"),
    "great_enemy": ("अधिशत्रु", "great enemy"),
}


def natural_relation(graha: str, other: str) -> str:
    friends, neutrals = NATURAL_FRIENDS[graha]
    if other in friends:
        return "friend"
    if other in neutrals:
        return "neutral"
    return "enemy"


def temporary_relation(chart, graha: str, other: str) -> str:
    """Grahas in the 2nd, 3rd, 4th, 10th, 11th or 12th from a graha are its
    temporary friends; all others are temporary enemies."""
    n = count_from(chart.grahas[graha].rashi, chart.grahas[other].rashi)
    return "friend" if n in (2, 3, 4, 10, 11, 12) else "enemy"


def compound_relation(chart, graha: str, other: str) -> str:
    """Panchadha maitri: natural and temporary friendship combined."""
    nat = natural_relation(graha, other)
    tmp = temporary_relation(chart, graha, other)
    table = {
        ("friend", "friend"): "great_friend", ("friend", "enemy"): "neutral",
        ("neutral", "friend"): "friend", ("neutral", "enemy"): "enemy",
        ("enemy", "friend"): "neutral", ("enemy", "enemy"): "great_enemy",
    }
    return table[(nat, tmp)]


def state(graha: str, rashi: int, degree: float) -> str:
    """'exalted', 'debilitated', 'moolatrikona', 'own' or 'other'."""
    ex_rashi, _ = EXALTATION[graha]
    if rashi == ex_rashi and degree < PARTIAL_EXALTATION.get(graha, 30):
        return "exalted"
    if rashi == debilitation(graha)[0]:
        return "debilitated"
    mt_rashi, lo, hi = MOOLATRIKONA[graha]
    if rashi == mt_rashi and lo <= degree < hi:
        return "moolatrikona"
    if rashi in OWN_SIGNS[graha]:
        return "own"
    return "other"


def _from(chart, rashi: int) -> tuple[int, int]:
    """Houses of a rashi counted from the lagna and from the Moon."""
    return count_from(chart.lagna_rashi, rashi), count_from(chart.grahas["moon"].rashi, rashi)


def _neecha_bhanga(chart, graha: str) -> list[str]:
    """Reasons the debilitation is cancelled (an empty list if none)."""
    reasons = []
    deb_rashi = debilitation(graha)[0]
    checks = [
        (SIGN_LORD[deb_rashi], "lord of the debilitation sign"),
        (next((g for g in GRAHAS7 if EXALTATION[g][0] == deb_rashi), None),
         "graha exalted in that sign"),
        (SIGN_LORD[EXALTATION[graha][0]], "lord of its exaltation sign"),
    ]
    for other, role in checks:
        if other is None or other == graha:
            continue
        from_lagna, from_moon = _from(chart, chart.grahas[other].rashi)
        where = [label for label, h in (("lagna", from_lagna), ("Moon", from_moon)) if h in KENDRA]
        if where:
            reasons.append(f"{other} ({role}) is in a kendra from the {' and '.join(where)}")
    return reasons


def evaluate(chart) -> list[Fact]:
    facts = []
    for g in GRAHAS7:
        p = chart.grahas[g]
        rashi_key = RASHIS[p.rashi][0]
        s = state(g, p.rashi, p.degree_in_rashi)
        house = chart.house(g)
        common = dict(source=SRC_GRAHA_NATURE, houses=(house,), grahas=(g,))
        if s == "exalted":
            deep = EXALTATION[g][1]
            facts.append(Fact(
                f"dignity.{g}", "uchcha", "उच्च",
                f"{g} is exalted in {rashi_key} at {p.degree_in_rashi:.1f} deg "
                f"(deepest exaltation at {deep} deg).",
                "An exalted graha is at its strongest and gives its best results for "
                "the houses it rules and occupies.",
                "strong", **common))
        elif s == "debilitated":
            reasons = _neecha_bhanga(chart, g)
            facts.append(Fact(
                f"dignity.{g}", "neecha", "नीच",
                f"{g} is debilitated in {rashi_key}.",
                "A debilitated graha is at its weakest and struggles to give good "
                "results for the houses it rules and occupies.",
                "weak", **common))
            if reasons:
                facts.append(Fact(
                    f"neecha_bhanga.{g}", "neecha_bhanga", "नीचभंग",
                    f"The debilitation of {g} is cancelled: " + "; ".join(reasons) + ".",
                    "When debilitation is cancelled, the weakness is removed and the "
                    "graha can give good results, often after early struggle.",
                    "mixed", source=SRC_NEECHA_BHANGA, houses=(house,), grahas=(g,)))
        elif s == "moolatrikona":
            facts.append(Fact(
                f"dignity.{g}", "moolatrikona", "मूलत्रिकोण",
                f"{g} is in its moolatrikona in {rashi_key}.",
                "In moolatrikona a graha is strong, next only to exaltation.",
                "strong", **common))
        elif s == "own":
            facts.append(Fact(
                f"dignity.{g}", "swakshetra", "स्वराशि",
                f"{g} is in its own sign {rashi_key}.",
                "A graha in its own sign is strong and protects the matters of that house.",
                "strong", **common))
        else:
            lord = SIGN_LORD[p.rashi]
            rel = compound_relation(chart, g, lord)
            term, label = RELATION_NAMES[rel]
            nat = natural_relation(g, lord)
            effect = {"great_friend": "strong", "friend": "strong", "neutral": "mixed",
                      "enemy": "weak", "great_enemy": "weak"}[rel]
            facts.append(Fact(
                f"dignity.{g}", f"{rel}_sign", f"{term} राशि",
                f"{g} is in {rashi_key}, the sign of {lord}. {lord} is its natural "
                f"{nat}, and counting temporary friendship too, its {label}.",
                "A graha in a friend's sign gives good results; in an enemy's sign it "
                "is uncomfortable and its results are reduced.",
                effect, source=SRC_FRIENDSHIP, houses=(house,), grahas=(g, lord)))
    return facts
