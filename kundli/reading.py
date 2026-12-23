"""Everything the AI needs for one question: the chart, the moment asked
about, and every matched rule, optionally focused on a topic."""

from __future__ import annotations

from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from . import rules
from .chart import Chart
from .rules.tables import BHAVA_SIGNIFICATIONS, TOPICS, lord_of_house
from .timescale import jd_from_utc

ALWAYS = ("dasha.", "gochar.tarabala", "gochar.sade_sati", "gochar.moon", "paksha")


def parse_at(text: str | None, tz: str) -> datetime:
    """'2027-01-01', '2027-01-01 09:30' or None (now). Local time of `tz`."""
    if not text:
        return datetime.now(timezone.utc)
    text = text.strip().replace("T", " ")
    fmt = "%Y-%m-%d %H:%M" if " " in text else "%Y-%m-%d"
    local = datetime.strptime(text, fmt)
    if fmt == "%Y-%m-%d":
        local = local.replace(hour=12)
    return local.replace(tzinfo=ZoneInfo(tz))


def topic_block(chart: Chart, topic: str) -> dict:
    houses, karakas = TOPICS[topic]
    return {
        "name": topic,
        "houses": list(houses),
        "karakas": list(karakas),
        "house_lords": {h: lord_of_house(h, chart.lagna_rashi) for h in houses},
        "significations": {h: BHAVA_SIGNIFICATIONS[h] for h in houses},
    }


def _relevant(fact, houses, grahas) -> bool:
    if fact.id.startswith(ALWAYS):
        return True
    return bool(set(fact.houses) & houses or set(fact.grahas) & grahas)


def build_reading(chart: Chart, at: datetime, topic: str | None = None) -> dict:
    if topic is not None and topic not in TOPICS:
        raise ValueError(f"topic must be one of {sorted(TOPICS)}")
    jd = jd_from_utc(at)
    facts = rules.evaluate(chart, jd)
    out = {
        "chart": chart.to_dict(),
        "at": {"local": at.isoformat(timespec="minutes"), "jd_ut": round(jd, 6)},
        "rules_reviewed": all(f.reviewed for f in facts),
        "note": ("Every statement must come from these facts. Facts with reviewed=false "
                 "have not yet been checked against the cited text by a person."),
    }
    if topic:
        block = topic_block(chart, topic)
        houses = set(block["houses"])
        grahas = set(block["karakas"]) | set(block["house_lords"].values())
        facts = [f for f in facts if _relevant(f, houses, grahas)]
        out["topic"] = block
    out["facts"] = [f.to_dict() for f in facts]
    return out
