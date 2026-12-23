"""Nakshatras: the 27 lunar mansions of 13 deg 20' each, with 4 padas."""

from __future__ import annotations

from dataclasses import dataclass

SPAN = 360.0 / 27  # 13 deg 20'
PADA_SPAN = SPAN / 4  # 3 deg 20'

# (key, Devanagari name)
NAKSHATRAS = (
    ("ashwini", "अश्विनी"), ("bharani", "भरणी"), ("krittika", "कृत्तिका"),
    ("rohini", "रोहिणी"), ("mrigashira", "मृगशिरा"), ("ardra", "आर्द्रा"),
    ("punarvasu", "पुनर्वसु"), ("pushya", "पुष्य"), ("ashlesha", "आश्लेषा"),
    ("magha", "मघा"), ("purva_phalguni", "पूर्वा फाल्गुनी"),
    ("uttara_phalguni", "उत्तरा फाल्गुनी"), ("hasta", "हस्त"), ("chitra", "चित्रा"),
    ("swati", "स्वाती"), ("vishakha", "विशाखा"), ("anuradha", "अनुराधा"),
    ("jyeshtha", "ज्येष्ठा"), ("mula", "मूल"), ("purva_ashadha", "पूर्वाषाढा"),
    ("uttara_ashadha", "उत्तराषाढा"), ("shravana", "श्रवण"), ("dhanishta", "धनिष्ठा"),
    ("shatabhisha", "शतभिषा"), ("purva_bhadrapada", "पूर्वा भाद्रपदा"),
    ("uttara_bhadrapada", "उत्तरा भाद्रपदा"), ("revati", "रेवती"),
)

# Vimshottari lords repeat every 9 nakshatras, starting at Ashwini with Ketu.
LORDS = ("ketu", "venus", "sun", "moon", "mars", "rahu", "jupiter", "saturn", "mercury")


@dataclass(frozen=True)
class NakshatraPosition:
    index: int  # 0 (Ashwini) to 26 (Revati)
    pada: int  # 1 to 4
    fraction: float  # part of the nakshatra already traversed, 0 to 1

    @property
    def key(self) -> str:
        return NAKSHATRAS[self.index][0]

    @property
    def name(self) -> str:
        return NAKSHATRAS[self.index][1]

    @property
    def lord(self) -> str:
        return LORDS[self.index % 9]


def nakshatra_of(longitude: float) -> NakshatraPosition:
    lon = longitude % 360.0
    # 108 padas of 3 deg 20'. Multiplying before dividing keeps exact
    # boundaries exact (180.0 is the first point of Chitra pada 3).
    global_pada = min(int(lon * 108 / 360), 107)
    index = global_pada // 4
    fraction = min(max(lon * 27 / 360 - index, 0.0), 1.0)
    return NakshatraPosition(index, global_pada % 4 + 1, fraction)
