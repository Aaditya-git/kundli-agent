"""The rule checker: chart facts in, matched classical rules out. No AI.

Each rule is code that looks at the chart and, when its condition holds,
returns a Fact: what was found, what the text says it means, and the source.
The AI layer may only answer from these facts.

Every fact carries `reviewed=False` until a person has checked the rule
against the text it cites.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field

from .tables import Source


@dataclass(frozen=True)
class Fact:
    id: str  # unique and stable, e.g. "dignity.jupiter"
    rule: str  # rule family, e.g. "uchcha", "gajakesari"
    term: str  # the Sanskrit term in Devanagari, e.g. "उच्च"
    statement: str  # what is true in this chart (English)
    meaning: str  # what the cited text says it signifies (English)
    effect: str  # "strong", "weak", "mixed" or "info"
    source: Source
    houses: tuple[int, ...] = field(default=())  # houses this fact bears on
    grahas: tuple[str, ...] = field(default=())
    reviewed: bool = False

    def to_dict(self) -> dict:
        d = asdict(self)
        d["source"] = str(self.source)
        d["houses"] = list(self.houses)
        d["grahas"] = list(self.grahas)
        return d


def evaluate(chart, at_jd_ut: float | None = None) -> list[Fact]:
    """All matched natal rules, plus transit rules for `at_jd_ut` if given."""
    from . import dasha_rules, dignity, gochar, houses, yogas

    facts: list[Fact] = []
    facts += dignity.evaluate(chart)
    facts += houses.evaluate(chart)
    facts += yogas.evaluate(chart)
    if at_jd_ut is not None:
        facts += dasha_rules.evaluate(chart, at_jd_ut)
        facts += gochar.evaluate(chart, at_jd_ut)
    return facts
