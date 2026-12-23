"""Offline birth-place lookup over the GeoNames India gazetteer.

Users type a place the way they know it: "Pune", "पुणे", "Aurangabad,
Maharashtra" or a misspelling. The lookup returns ranked matches; when a
name is shared by several places, the caller should ask for the district or
state instead of guessing.
"""

from __future__ import annotations

import difflib
import gzip
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources

from .translit import ascii_fold, skeleton

_DATA = "data/places_in.tsv.gz"
FUZZY_CUTOFF = 0.78


@dataclass(frozen=True)
class Place:
    name: str
    latitude: float
    longitude: float  # east positive
    state: str
    district: str
    population: int
    tz: str
    devanagari: tuple[str, ...] = ()

    @property
    def label(self) -> str:
        parts = [self.name, self.district, self.state]
        return ", ".join(p for p in parts if p)


@dataclass(frozen=True)
class Lookup:
    query: str
    matches: tuple[Place, ...]
    exact: bool
    tiers: tuple[int, ...] = ()

    @property
    def found(self) -> bool:
        return bool(self.matches)

    @property
    def ambiguous(self) -> bool:
        """More than one plausible place: ask which one is meant.

        A single large city with only tiny namesakes is not ambiguous.
        """
        if len(self.matches) < 2:
            return False
        if self.tiers and len(self.tiers) > 1 and self.tiers[1] > self.tiers[0]:
            return False  # only one place matches at the best tier
        top, second = self.matches[0], self.matches[1]
        return not (top.population >= 100_000 and second.population * 20 < top.population)

    @property
    def best(self) -> Place | None:
        return self.matches[0] if self.matches else None


class _Index:
    """Rows are kept as raw strings and turned into Place objects on demand,
    which keeps loading 549,000 places to about a second."""

    def __init__(self) -> None:
        self.rows: list[list[str]] = []
        self.by_key: dict[str, list[int]] = {}
        self.by_deva: dict[str, list[int]] = {}
        self.keys_by_initial: dict[str, set[str]] = {}
        raw = resources.files("kundli").joinpath(_DATA).read_bytes()
        for line in gzip.decompress(raw).decode("utf-8").splitlines():
            if line.startswith("#"):
                continue
            row = line.split("\t")
            idx = len(self.rows)
            self.rows.append(row)
            for key in row[1].split("|"):
                if key:
                    self.by_key.setdefault(key, []).append(idx)
                    self.keys_by_initial.setdefault(key[0], set()).add(key)
            if row[8]:
                for d in row[8].split("|"):
                    self.by_deva.setdefault(d, []).append(idx)

    def place(self, idx: int) -> Place:
        name, _, lat, lon, state, district, pop, tz, deva = self.rows[idx]
        return Place(name, float(lat), float(lon), state, district, int(pop), tz,
                     tuple(d for d in deva.split("|") if d))


@lru_cache(maxsize=1)
def _index() -> _Index:
    return _Index()


def _region_matches(place: Place, region: str) -> bool:
    key = skeleton(region)
    if not key:
        return True
    for field in (place.state, place.district):
        fk = skeleton(field)
        if fk and (fk.startswith(key) or key.startswith(fk)
                   or difflib.SequenceMatcher(None, key, fk).ratio() >= 0.8):
            return True
    return False


def _folded(text: str) -> str:
    return ascii_fold(text).lower().strip()


def lookup(query: str, limit: int = 10) -> Lookup:
    """Find a birth place. Each part after a comma narrows by district or
    state, so a full label like "Aurangabad, Aurangabad, Maharashtra" works.

    Matches are tiered: same spelling first, then same sound (skeleton),
    then close misspellings; within a tier, larger places come first.
    """
    name, *regions = [part.strip() for part in query.split(",")]
    index = _index()
    key = skeleton(name)

    tiers: dict[int, int] = {}
    for i in index.by_deva.get(name, []):
        tiers[i] = 0
    for i in index.by_key.get(key, []):
        same = _folded(index.rows[i][0]) == _folded(name)
        tiers.setdefault(i, 0 if same else 1)
    exact = bool(tiers)
    if not tiers and key:
        candidates = [
            k for k in index.keys_by_initial.get(key[0], ())
            if abs(len(k) - len(key)) <= 2
        ]
        for k in difflib.get_close_matches(key, candidates, n=5, cutoff=FUZZY_CUTOFF):
            for i in index.by_key[k]:
                tiers.setdefault(i, 2)

    places = [(t, index.place(i)) for i, t in tiers.items()]
    for region in regions:
        if not region:
            continue
        narrowed = [(t, p) for t, p in places if _region_matches(p, region)]
        places = narrowed or places
    places.sort(key=lambda tp: (tp[0], -tp[1].population))
    if places:
        top_tier = places[0][0]
        places = [tp for tp in places if tp[0] == top_tier] + \
                 [tp for tp in places if tp[0] != top_tier]
    return Lookup(query, tuple(p for _, p in places[:limit]), exact,
                  tuple(t for t, _ in places[:limit]))
