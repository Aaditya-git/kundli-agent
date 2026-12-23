"""Command line.

    kundli                      ask for birth details, then show the kundli
    kundli chart --date 1995-08-15 --time 06:30 --place "Pune"
    kundli chart --date 1995-08-15 --time 06:30 --place "पुणे" --json
    kundli place "Aurangabad"
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, time, timezone

from . import places
from .chart import RASHIS, Chart, build_chart
from .grahas import GRAHAS
from .png import svg_to_png
from .reading import build_reading, parse_at
from .rules.tables import TOPICS
from .svg import chart_svg
from .timescale import jd_from_utc

GRAHA_NAMES = {
    "sun": "सूर्य", "moon": "चंद्र", "mars": "मंगल", "mercury": "बुध", "jupiter": "गुरु",
    "venus": "शुक्र", "saturn": "शनि", "rahu": "राहु", "ketu": "केतु",
}


def _resolve(query: str) -> places.Place | None:
    found = places.lookup(query)
    if not found.found:
        print(f"No place found for {query!r}. Check the spelling.", file=sys.stderr)
        return None
    if found.ambiguous:
        print(f"Several places are called {query!r}. Add the state or district, "
              f"for example \"{query}, {found.matches[0].state}\":", file=sys.stderr)
        for p in found.matches[:8]:
            print(f"  {p.label}", file=sys.stderr)
        return None
    return found.best


def _print_chart(c: Chart) -> None:
    d = c.to_dict()
    print(f"Birth: {d['birth']['date']} {d['birth']['time']} ({d['birth']['tz']}), "
          f"{d['place']['name']}")
    print(f"Lahiri ayanamsa: {d['settings']['ayanamsa_degrees']:.4f}°")
    lg = d["lagna"]
    rashi_hi = RASHIS[lg["rashi_index"]][1]
    print(f"Lagna: {rashi_hi} ({lg['rashi']}) {lg['dms']}, {lg['nakshatra']} pada {lg['pada']}")
    print()
    print(f"{'Graha':12}{'Rashi':16}{'Degree':12}{'House':7}{'Nakshatra':24}{'D9':12}")
    for key in GRAHAS:
        g = d["grahas"][key]
        name = f"{GRAHA_NAMES[key]}{' (R)' if g['retrograde'] else ''}"
        rashi = f"{RASHIS[g['rashi_index']][1]} {g['rashi']}"
        nak = f"{g['nakshatra']} {g['pada']}"
        print(f"{name:12}{rashi:16}{g['dms']:12}{g['house']:<7}{nak:24}{g['navamsa']:12}")
    print()
    chain = " > ".join(p["lord"] for p in d["dasha"]["running"])
    print(f"Dasha at birth: {chain}")
    now = c.running_dasha(jd_from_utc(datetime.now(timezone.utc)))
    if now:
        print(f"Dasha now: {' > '.join(p.lord for p in now)}")
    for md in d["dasha"]["mahadashas"]:
        print(f"  {md['lord']:8} {md['start']} to {md['end']}")
    for w in d["warnings"]:
        print(f"\nNote: {w}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="kundli", description="Vedic birth chart engine")
    sub = parser.add_subparsers(dest="command", required=True)

    c = sub.add_parser("chart", help="build a birth chart")
    c.add_argument("--date", required=True, help="birth date, YYYY-MM-DD")
    c.add_argument("--time", required=True, help="birth time, HH:MM (24-hour, local)")
    c.add_argument("--place", required=True, help='birth place, e.g. "Pune" or "Aurangabad, Bihar"')
    c.add_argument("--node", choices=("mean", "true"), default="mean", help="Rahu/Ketu node")
    c.add_argument("--json", action="store_true", help="print the full chart as JSON")
    c.add_argument("--svg", metavar="FILE", help="also write the kundli image as SVG")
    c.add_argument("--png", metavar="FILE", help="also write the kundli image as PNG")
    c.add_argument("--lang", choices=("hi", "mr"), default="hi", help="label language")

    r = sub.add_parser("reading", help="chart plus matched rules as JSON, for the AI layer")
    r.add_argument("--date", required=True, help="birth date, YYYY-MM-DD")
    r.add_argument("--time", required=True, help="birth time, HH:MM (24-hour, local)")
    r.add_argument("--place", required=True, help="birth place")
    r.add_argument("--at", help="moment asked about, YYYY-MM-DD or 'YYYY-MM-DD HH:MM' (default now)")
    r.add_argument("--topic", choices=sorted(TOPICS), help="focus the facts on one topic")
    r.add_argument("--node", choices=("mean", "true"), default="mean")
    r.add_argument("--png", metavar="FILE", help="also write the kundli image as PNG")
    r.add_argument("--lang", choices=("hi", "mr"), default="hi")

    p = sub.add_parser("place", help="look up a birth place")
    p.add_argument("query")
    p.add_argument("--json", action="store_true", help="matches as JSON")

    if not (sys.argv[1:] if argv is None else argv):
        from .wizard import main as wizard_main

        return wizard_main()
    args = parser.parse_args(argv)
    if args.command == "place":
        found = places.lookup(args.query)
        if args.json:
            print(json.dumps({
                "query": args.query, "found": found.found, "ambiguous": found.ambiguous,
                "matches": [{"label": pl.label, "name": pl.name, "district": pl.district,
                             "state": pl.state, "latitude": pl.latitude,
                             "longitude": pl.longitude, "population": pl.population,
                             "devanagari": list(pl.devanagari)} for pl in found.matches],
            }, ensure_ascii=False, indent=2))
        else:
            for pl in found.matches:
                print(f"{pl.label}  ({pl.latitude:.4f}, {pl.longitude:.4f}, pop {pl.population})")
        return 0 if found.found else 1

    place = _resolve(args.place)
    if place is None:
        return 2
    chart = build_chart(date.fromisoformat(args.date), time.fromisoformat(args.time),
                        place, node=args.node)
    if args.command == "reading":
        out = build_reading(chart, parse_at(args.at, place.tz), args.topic)
        if args.png:
            try:
                out["image"] = str(svg_to_png(chart_svg(chart, lang=args.lang), args.png))
            except RuntimeError as err:
                out["image_error"] = str(err)
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    if args.json:
        print(json.dumps(chart.to_dict(), ensure_ascii=False, indent=2))
    else:
        _print_chart(chart)
    if args.svg:
        with open(args.svg, "w", encoding="utf-8") as f:
            f.write(chart_svg(chart, lang=args.lang))
        print(f"Kundli image written to {args.svg}", file=sys.stderr)
    if args.png:
        try:
            svg_to_png(chart_svg(chart, lang=args.lang), args.png)
        except RuntimeError as err:
            print(f"Could not write PNG: {err}", file=sys.stderr)
            return 3
        print(f"Kundli image written to {args.png}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
