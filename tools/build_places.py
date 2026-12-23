"""Build kundli/data/places_in.tsv.gz from the GeoNames India dump.

GeoNames (https://www.geonames.org, CC BY 4.0) lists every Indian city, town
and many villages with coordinates and time zone. This keeps populated places
only, with state and district names resolved, plus any Devanagari spellings.

Usage:
    python tools/build_places.py [--raw DIR]
"""

from __future__ import annotations

import argparse
import gzip
import re
import sys
import tempfile
import urllib.request
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from kundli.translit import skeleton  # noqa: E402

BASE = "https://download.geonames.org/export/dump/"
OUT = Path(__file__).resolve().parent.parent / "kundli" / "data" / "places_in.tsv.gz"
SKIP_CODES = {"PPLQ", "PPLH", "PPLW"}  # abandoned, historical, destroyed
DEVANAGARI = re.compile("[\u0900-\u097F]")
LATIN = re.compile(r"^[A-Za-z\u00C0-\u024F\u1E00-\u1EFF .'-]+$")
# Old and alternate Latin names (Bombay, Bangalore) are kept for towns.
ALT_NAME_MIN_POPULATION = 5000


def download(raw: Path) -> None:
    raw.mkdir(parents=True, exist_ok=True)
    for name in ("IN.zip", "admin1CodesASCII.txt", "admin2Codes.txt"):
        target = raw / name
        if not target.exists():
            print(f"downloading {name}")
            urllib.request.urlretrieve(BASE + name, target)
    if not (raw / "IN.txt").exists():
        with zipfile.ZipFile(raw / "IN.zip") as z:
            z.extract("IN.txt", raw)


def admin_names(path: Path) -> dict[str, str]:
    out = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        code, name = line.split("\t")[:2]
        if code.startswith("IN."):
            out[code] = name
    return out


def clean(text: str) -> str:
    return text.replace("\t", " ").replace("|", " ").strip()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=None)
    args = parser.parse_args()
    raw = args.raw or Path(tempfile.mkdtemp(prefix="geonames_"))
    download(raw)
    states = admin_names(raw / "admin1CodesASCII.txt")
    districts = admin_names(raw / "admin2Codes.txt")

    rows = 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(raw / "IN.txt", encoding="utf-8") as src, \
            gzip.open(OUT, "wt", encoding="utf-8", compresslevel=9) as dst:
        dst.write("# GeoNames (geonames.org), CC BY 4.0. Built by tools/build_places.py\n")
        dst.write("# name\tkeys\tlat\tlon\tstate\tdistrict\tpopulation\ttz\tdevanagari\n")
        for line in src:
            f = line.rstrip("\n").split("\t")
            if f[6] != "P" or f[7] in SKIP_CODES:
                continue
            state = states.get(f"IN.{f[10]}", "")
            district = districts.get(f"IN.{f[10]}.{f[11]}", "")
            alternates = [clean(a) for a in f[3].split(",") if a.strip()]
            deva = sorted({a for a in alternates if DEVANAGARI.search(a)})
            keys = [skeleton(f[1])]
            if int(f[14] or 0) >= ALT_NAME_MIN_POPULATION:
                keys += [skeleton(a) for a in alternates if LATIN.match(a)]
            keys = list(dict.fromkeys(k for k in keys if k))
            dst.write("\t".join([
                clean(f[1]),
                "|".join(keys),
                f"{float(f[4]):.4f}",
                f"{float(f[5]):.4f}",
                clean(state),
                clean(district),
                f[14] or "0",
                f[17] or "Asia/Kolkata",
                "|".join(deva),
            ]) + "\n")
            rows += 1
    print(f"wrote {rows} places to {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
