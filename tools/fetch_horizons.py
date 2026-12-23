"""Fetch reference positions from NASA JPL Horizons into a test fixture.

Horizons quantity 31 is the observer-centred apparent ecliptic longitude and
latitude, referred to the ecliptic and equinox of date. The engine never
calls Horizons; this tool only records reference values for the tests.

Usage:
    python tools/fetch_horizons.py
"""

from __future__ import annotations

import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kundli.timescale import jd_from_utc  # noqa: E402

API = "https://ssd.jpl.nasa.gov/api/horizons.api"
OUT = Path(__file__).resolve().parent.parent / "tests" / "fixtures" / "horizons.json"

BODIES = {
    "sun": "10",
    "moon": "301",
    "mercury": "199",
    "venus": "299",
    "mars": "499",
    "jupiter": "599",
    "saturn": "699",
}

# 20 moments (UT) spread over 1900 to 2050.
MOMENTS_UT = [
    "1900-03-15 06:00", "1915-07-04 12:30", "1931-11-20 03:15",
    "1943-06-01 05:30", "1947-08-14 18:30", "1955-02-10 22:00",
    "1962-09-30 09:45", "1969-07-20 20:17", "1977-04-12 14:00",
    "1984-12-31 23:59", "1991-05-21 01:10", "1997-08-31 04:00",
    "2000-01-01 12:00", "2004-10-26 17:20", "2010-06-15 08:00",
    "2016-02-29 11:11", "2020-12-21 18:20", "2026-04-14 07:30",
    "2035-09-02 02:00", "2049-11-30 16:45",
]


def query(command: str) -> list[tuple[float, float, float]]:
    params = {
        "format": "json",
        "COMMAND": f"'{command}'",
        "OBJ_DATA": "NO",
        "MAKE_EPHEM": "YES",
        "EPHEM_TYPE": "OBSERVER",
        "CENTER": "'500@399'",
        "TIME_TYPE": "UT",
        "TLIST_TYPE": "JD",
        "TLIST": "\n".join(f"'{_jd(m)}'" for m in MOMENTS_UT),
        "QUANTITIES": "'31'",
        "ANG_FORMAT": "DEG",
        "CSV_FORMAT": "YES",
        "EXTRA_PREC": "YES",
    }
    url = API + "?" + urllib.parse.urlencode(params)
    with urllib.request.urlopen(url, timeout=60) as resp:
        text = json.load(resp)["result"]
    rows = text.split("$$SOE")[1].split("$$EOE")[0].strip().splitlines()
    out = []
    for row in rows:
        cells = [c.strip() for c in row.split(",")]
        # Date (UT), flags, flags, ObsEcLon, ObsEcLat
        values = [c for c in cells if c]
        stamp = datetime.strptime(values[0], "%Y-%b-%d %H:%M:%S.%f")
        jd = round(jd_from_utc(stamp.replace(tzinfo=timezone.utc)), 8)
        lon, lat = float(values[-2]), float(values[-1])
        out.append((jd, lon, lat))
    return out


def _jd(stamp: str) -> float:
    dt = datetime.strptime(stamp, "%Y-%m-%d %H:%M").replace(tzinfo=timezone.utc)
    return round(jd_from_utc(dt), 8)


def main() -> None:
    fixture = {
        "source": "NASA JPL Horizons, quantity 31 (apparent ecliptic of date), geocentre",
        "moments_ut": MOMENTS_UT,
        "bodies": {},
    }
    for name, command in BODIES.items():
        print(f"fetching {name}")
        fixture["bodies"][name] = [
            {"jd_ut": jd, "lon": lon, "lat": lat} for jd, lon, lat in query(command)
        ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(fixture, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
