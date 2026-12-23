"""Core yogas: Gajakesari, Pancha Mahapurusha, Kemadruma, Viparita raja
yogas, Raja yoga from kendra and trikona lords, and parivartana."""

from __future__ import annotations

from itertools import combinations

from . import Fact
from .dignity import state
from .houses import aspected_houses, combust
from .tables import (
    DUSTHANA,
    KENDRA,
    SIGN_LORD,
    SRC_CHANDRA_YOGA,
    SRC_MAHAPURUSHA,
    SRC_PARIVARTANA,
    SRC_RAJA_YOGA,
    SRC_VIPARITA,
    TRIKONA,
    count_from,
    houses_ruled,
    lord_of_house,
)

MAHAPURUSHA = {
    "mars": ("ruchaka", "रुचक", "courage, a strong body, leadership and success against rivals"),
    "mercury": ("bhadra", "भद्र", "sharp intelligence, eloquence and learning"),
    "jupiter": ("hamsa", "हंस", "righteousness, wisdom, good character and respect"),
    "venus": ("malavya", "मालव्य", "comforts, vehicles, refinement, art and a happy married life"),
    "saturn": ("shasha", "शश", "authority over many people and success in organised work"),
}

VIPARITA = {
    6: ("harsha", "हर्ष", "good health, happiness and victory over enemies"),
    8: ("sarala", "सरल", "fearlessness, learning and prosperity"),
    12: ("vimala", "विमल", "good conduct, independence and careful use of money"),
}


def _gajakesari(chart) -> list[Fact]:
    n = count_from(chart.grahas["moon"].rashi, chart.grahas["jupiter"].rashi)
    if n not in KENDRA:
        return []
    jup = chart.grahas["jupiter"]
    weak = []
    if state("jupiter", jup.rashi, jup.degree_in_rashi) == "debilitated":
        weak.append("Jupiter is debilitated")
    if combust(chart, "jupiter"):
        weak.append("Jupiter is combust")
    note = f" It is weakened because {' and '.join(weak)}." if weak else ""
    return [Fact(
        "yoga.gajakesari", "gajakesari", "गजकेसरी योग",
        f"Jupiter is in the {n}{_suffix(n)} house from the Moon (a kendra).{note}",
        "Gajakesari yoga gives intelligence, fame, wealth and lasting reputation, and "
        "helps overcome opponents. A weak Jupiter reduces its results.",
        "mixed" if weak else "strong", SRC_CHANDRA_YOGA,
        houses=(chart.house("moon"), chart.house("jupiter")), grahas=("moon", "jupiter"))]


def _mahapurusha(chart) -> list[Fact]:
    out = []
    for g, (key, term, gives) in MAHAPURUSHA.items():
        p = chart.grahas[g]
        s = state(g, p.rashi, p.degree_in_rashi)
        h = chart.house(g)
        if h in KENDRA and s in ("exalted", "moolatrikona", "own"):
            out.append(Fact(
                f"yoga.{key}", key, f"{term} योग",
                f"{g} is in house {h} (a kendra) in its {'exaltation' if s == 'exalted' else 'own'} "
                f"sign, forming {key.capitalize()} yoga, one of the five Mahapurusha yogas.",
                f"{key.capitalize()} yoga gives {gives}.",
                "strong", SRC_MAHAPURUSHA, houses=(h,), grahas=(g,)))
    return out


def _kemadruma(chart) -> list[Fact]:
    moon = chart.grahas["moon"].rashi
    counted = ("mars", "mercury", "jupiter", "venus", "saturn")
    near = [g for g in counted if count_from(moon, chart.grahas[g].rashi) in (2, 12)]
    if near:
        return []
    cancel = []
    for g in counted:
        from_lagna = count_from(chart.lagna_rashi, chart.grahas[g].rashi)
        from_moon = count_from(moon, chart.grahas[g].rashi)
        if from_lagna in KENDRA or from_moon in KENDRA:
            cancel.append(g)
    base = ("No graha other than the Sun, Rahu and Ketu is in the 2nd or 12th house from "
            "the Moon, forming Kemadruma yoga.")
    if cancel:
        return [Fact(
            "yoga.kemadruma", "kemadruma_bhanga", "केमद्रुम भंग",
            base + f" It is cancelled because {', '.join(cancel)} "
            f"{'is' if len(cancel) == 1 else 'are'} in a kendra from the lagna or the Moon.",
            "Kemadruma alone signals struggle and lack of support, but when cancelled "
            "its bad effects do not apply.",
            "mixed", SRC_CHANDRA_YOGA, houses=(chart.house("moon"),), grahas=("moon",) + tuple(cancel))]
    return [Fact(
        "yoga.kemadruma", "kemadruma", "केमद्रुम योग", base,
        "Kemadruma yoga signals periods of struggle and a feeling of lacking support; "
        "other strengths in the chart can soften it.",
        "weak", SRC_CHANDRA_YOGA, houses=(chart.house("moon"),), grahas=("moon",))]


def _viparita(chart) -> list[Fact]:
    out = []
    lr = chart.lagna_rashi
    for h, (key, term, gives) in VIPARITA.items():
        lord = lord_of_house(h, lr)
        placed = chart.house(lord)
        if placed in DUSTHANA:
            out.append(Fact(
                f"yoga.{key}", key, f"{term} योग",
                f"The lord of house {h}, {lord}, is in house {placed} (a dusthana), forming "
                f"{key.capitalize()} yoga, a Viparita raja yoga.",
                f"{key.capitalize()} yoga turns difficulty to advantage and gives {gives}.",
                "strong", SRC_VIPARITA, houses=(h, placed), grahas=(lord,)))
    return out


def _related(chart, a: str, b: str) -> str | None:
    ga, gb = chart.grahas[a], chart.grahas[b]
    if ga.rashi == gb.rashi:
        return "conjunction"
    if SIGN_LORD[ga.rashi] == b and SIGN_LORD[gb.rashi] == a:
        return "exchange of signs"
    if chart.house(b) in aspected_houses(chart, a) and chart.house(a) in aspected_houses(chart, b):
        return "mutual aspect"
    return None


def _raja_yogas(chart) -> list[Fact]:
    lr = chart.lagna_rashi
    kendra_lords = {lord_of_house(h, lr) for h in KENDRA}
    trikona_lords = {lord_of_house(h, lr) for h in TRIKONA}
    out, seen = [], set()
    for a in sorted(kendra_lords):
        for b in sorted(trikona_lords):
            if a == b or frozenset((a, b)) in seen:
                continue
            how = _related(chart, a, b)
            if not how:
                continue
            seen.add(frozenset((a, b)))
            # The lagna lord counts as auspicious even when it also rules a dusthana.
            lagna_lord = lord_of_house(1, lr)
            tainted = [g for g in (a, b) if g != lagna_lord
                       and any(h in DUSTHANA for h in houses_ruled(g, lr))]
            ka = ", ".join(str(h) for h in houses_ruled(a, lr) if h in KENDRA)
            tb = ", ".join(str(h) for h in houses_ruled(b, lr) if h in TRIKONA)
            note = (f" {', '.join(tainted)} also rule{'s' if len(tainted) == 1 else ''} a "
                    f"dusthana, which mixes the result." if tainted else "")
            out.append(Fact(
                f"yoga.raja.{a}.{b}", "raja_yoga", "राजयोग",
                f"{a} (lord of kendra house {ka}) and {b} (lord of trikona house {tb}) are joined by "
                f"{how}, forming a Raja yoga.{note}",
                "A Raja yoga from kendra and trikona lords gives rise in status, authority "
                "and success, especially in the dashas of the grahas forming it.",
                "mixed" if tainted else "strong", SRC_RAJA_YOGA,
                houses=tuple(sorted(set(houses_ruled(a, lr) + houses_ruled(b, lr)))), grahas=(a, b)))
    return out


def _parivartana(chart) -> list[Fact]:
    out = []
    seven = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")
    for a, b in combinations(seven, 2):
        ga, gb = chart.grahas[a], chart.grahas[b]
        if SIGN_LORD[ga.rashi] == b and SIGN_LORD[gb.rashi] == a:
            ha, hb = chart.house(a), chart.house(b)
            out.append(Fact(
                f"parivartana.{a}.{b}", "parivartana", "परिवर्तन योग",
                f"{a} and {b} are in each other's signs (houses {ha} and {hb}).",
                "In an exchange each graha acts as if in its own sign, binding the matters "
                "of the two houses together. Exchanges involving the 6th, 8th or 12th bring "
                "mixed results.",
                "mixed" if {ha, hb} & set(DUSTHANA) else "strong", SRC_PARIVARTANA,
                houses=(ha, hb), grahas=(a, b)))
    return out


def _suffix(n: int) -> str:
    return {1: "st", 2: "nd", 3: "rd"}.get(n, "th")


def evaluate(chart) -> list[Fact]:
    return (_gajakesari(chart) + _mahapurusha(chart) + _kemadruma(chart)
            + _viparita(chart) + _raja_yogas(chart) + _parivartana(chart))
