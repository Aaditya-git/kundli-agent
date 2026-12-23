"""Hindi and Marathi labels for charts and tables.

Rashi and nakshatra names are Sanskrit and shared by both languages. Graha
names and a few words differ in spelling (मंगल / मंगळ, भाव / स्थान).
"""

from __future__ import annotations

from .chart import RASHIS
from .nakshatra import NAKSHATRAS

LANGUAGES = ("hi", "mr")

GRAHA_FULL = {
    "hi": {"sun": "सूर्य", "moon": "चंद्र", "mars": "मंगल", "mercury": "बुध",
           "jupiter": "गुरु", "venus": "शुक्र", "saturn": "शनि", "rahu": "राहु", "ketu": "केतु"},
    "mr": {"sun": "सूर्य", "moon": "चंद्र", "mars": "मंगळ", "mercury": "बुध",
           "jupiter": "गुरू", "venus": "शुक्र", "saturn": "शनी", "rahu": "राहू", "ketu": "केतू"},
}

# Two-letter forms printed inside chart houses, as in printed kundlis.
GRAHA_SHORT = {"sun": "सू", "moon": "चं", "mars": "मं", "mercury": "बु", "jupiter": "गु",
               "venus": "शु", "saturn": "श", "rahu": "रा", "ketu": "के"}

WORDS = {
    "hi": {"title": "जन्म कुंडली", "lagna": "लग्न", "lagna_short": "ल", "graha": "ग्रह",
           "rashi": "राशि", "degree": "अंश", "nakshatra": "नक्षत्र", "house": "भाव",
           "vakri": "वक्री", "vakri_short": "व", "navamsa": "नवांश", "dasha": "दशा",
           "pada": "चरण", "birth": "जन्म", "place": "स्थान"},
    "mr": {"title": "जन्म कुंडली", "lagna": "लग्न", "lagna_short": "ल", "graha": "ग्रह",
           "rashi": "राशी", "degree": "अंश", "nakshatra": "नक्षत्र", "house": "स्थान",
           "vakri": "वक्री", "vakri_short": "व", "navamsa": "नवांश", "dasha": "दशा",
           "pada": "चरण", "birth": "जन्म", "place": "ठिकाण"},
}

_DEVANAGARI_DIGITS = str.maketrans("0123456789", "०१२३४५६७८९")


def check(lang: str) -> str:
    if lang not in LANGUAGES:
        raise ValueError(f"language must be one of {LANGUAGES}")
    return lang


def graha(key: str, lang: str) -> str:
    return GRAHA_FULL[check(lang)][key]


def rashi(index: int) -> str:
    return RASHIS[index][1]


def nakshatra(key: str) -> str:
    return dict(NAKSHATRAS)[key]


def word(key: str, lang: str) -> str:
    return WORDS[check(lang)][key]


def digits(text: str | int, devanagari: bool = True) -> str:
    text = str(text)
    return text.translate(_DEVANAGARI_DIGITS) if devanagari else text
