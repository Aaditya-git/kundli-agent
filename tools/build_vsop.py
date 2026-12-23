"""Build kundli/data/vsop87d.json from the official VSOP87D series.

VSOP87 (Bretagnon and Francou, 1988) gives heliocentric planet positions as
sums of cosine terms A * cos(B + C*T) * T**alpha, with T in Julian millennia
from J2000. The full series hold thousands of terms per planet. Most are far
below the accuracy a birth chart needs, so this tool drops terms whose size
over the supported time span stays under a threshold.

Usage:
    python tools/build_vsop.py [--raw DIR] [--threshold 1e-7]

Raw files are downloaded from IMCCE into DIR (default: a temporary folder).
"""

from __future__ import annotations

import argparse
import json
import tempfile
import urllib.request
from pathlib import Path

SOURCE = "https://ftp.imcce.fr/pub/ephem/planets/vsop87/VSOP87D.{ext}"
PLANETS = {
    "earth": "ear",
    "mercury": "mer",
    "venus": "ven",
    "mars": "mar",
    "jupiter": "jup",
    "saturn": "sat",
}
COORDS = {1: "L", 2: "B", 3: "R"}
# Supported span: 1700 to 2300, so |T| <= 0.3 millennia.
T_MAX = 0.3
OUT = Path(__file__).resolve().parent.parent / "kundli" / "data" / "vsop87d.json"


def download(raw_dir: Path) -> None:
    raw_dir.mkdir(parents=True, exist_ok=True)
    for ext in PLANETS.values():
        target = raw_dir / f"VSOP87D.{ext}"
        if not target.exists():
            print(f"downloading {target.name}")
            urllib.request.urlretrieve(SOURCE.format(ext=ext), target)


def parse(path: Path) -> dict[str, list[list[list[float]]]]:
    """Return {coord: [series for alpha=0, alpha=1, ...]}, each term [A, B, C]."""
    series: dict[str, list[list[list[float]]]] = {c: [] for c in COORDS.values()}
    current: list[list[float]] | None = None
    for line in path.read_text().splitlines():
        if line.startswith(" VSOP87"):
            coord = COORDS[int(line[41])]
            alpha = int(line[59])
            while len(series[coord]) <= alpha:
                series[coord].append([])
            current = series[coord][alpha]
        elif line.strip():
            fields = line.split()
            a, b, c = (float(x) for x in fields[-3:])
            assert current is not None
            current.append([a, b, c])
    return series


def truncate(series, threshold: float):
    kept, total = 0, 0
    out = {}
    for coord, by_alpha in series.items():
        out[coord] = []
        for alpha, terms in enumerate(by_alpha):
            scale = T_MAX**alpha
            keep = [t for t in terms if abs(t[0]) * scale >= threshold]
            out[coord].append(keep)
            kept += len(keep)
            total += len(terms)
    return out, kept, total


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw", type=Path, default=None)
    parser.add_argument("--threshold", type=float, default=1e-7)
    args = parser.parse_args()
    raw = args.raw or Path(tempfile.mkdtemp(prefix="vsop87_"))
    download(raw)
    data = {
        "source": "VSOP87D, Bretagnon and Francou 1988, IMCCE",
        "frame": "heliocentric, dynamical ecliptic and equinox of date",
        "units": "L, B in radians; R in au; T in Julian millennia TDB from J2000",
        "threshold": args.threshold,
        "planets": {},
    }
    for name, ext in PLANETS.items():
        trimmed, kept, total = truncate(parse(raw / f"VSOP87D.{ext}"), args.threshold)
        data["planets"][name] = trimmed
        print(f"{name:8s} kept {kept:5d} of {total:5d} terms")
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(data, separators=(",", ":")))
    print(f"wrote {OUT} ({OUT.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
