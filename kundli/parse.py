"""Read birth dates and times the way people actually say them.

Dates: "15-08-1995", "15/8/1995", "15 Aug 1995", "15 अगस्त 1995",
"१५ ऑगस्ट १९९५". Day comes before month, as in India.

Times: "6:30", "06:30", "6.30 pm", "सुबह 6:30", "सकाळी ६.३०", "शाम 7 बजे",
"रात 11", "18:45". When a 12-hour time has no morning or evening word, the
result says so, and the caller should ask.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import date, time

_DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")

MONTHS = {
    # English
    "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
    "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
    "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10,
    "october": 10, "nov": 11, "november": 11, "dec": 12, "december": 12,
    # Hindi
    "जनवरी": 1, "फ़रवरी": 2, "फरवरी": 2, "मार्च": 3, "अप्रैल": 4, "मई": 5,
    "जून": 6, "जुलाई": 7, "अगस्त": 8, "सितंबर": 9, "सितम्बर": 9,
    "अक्टूबर": 10, "अक्तूबर": 10, "नवंबर": 11, "नवम्बर": 11, "दिसंबर": 12, "दिसम्बर": 12,
    # Marathi
    "जानेवारी": 1, "फेब्रुवारी": 2, "एप्रिल": 4, "मे": 5, "जुलै": 7,
    "ऑगस्ट": 8, "सप्टेंबर": 9, "ऑक्टोबर": 10, "नोव्हेंबर": 11, "डिसेंबर": 12,
}

MORNING = ("am", "a.m.", "morning", "subah", "subha", "savere", "sakali", "sakal", "pahate",
           "सुबह", "सवेरे", "प्रातः", "सकाळी", "सकाळ", "पहाटे")
AFTERNOON = ("afternoon", "dopahar", "dopehar", "dupari", "dupar",
             "दोपहर", "दुपारी", "दुपार")
EVENING = ("pm", "p.m.", "evening", "shaam", "sham", "sandhyakali", "sandhyakal",
           "शाम", "सायं", "संध्याकाळी", "संध्याकाळ", "सायंकाळी")
NIGHT = ("night", "raat", "rat", "ratri", "ratra", "रात", "रात्रि", "रात्री", "रात्र")
FILLER = ("बजे", "वाजता", "वाजून", "मिनट", "मिनिटे", "को", "ला", "baje", "vajta",
          "at", "o'clock", "oclock", "around", "approx", "लगभग", "सुमारास", "आसपास")
UNKNOWN = ("पता नहीं", "मालूम नहीं", "माहित नाही", "माहीत नाही", "don't know",
           "dont know", "unknown", "not sure", "pata nahi", "mahit nahi")


def _remove_word(s: str, word: str) -> tuple[str, bool]:
    """Remove a word; Latin words must stand alone ("am" is not in "shaam")."""
    if word.isascii():
        pattern = r"(?<![a-z])" + re.escape(word) + r"(?![a-z])"
    else:
        pattern = re.escape(word)
    new, n = re.subn(pattern, " ", s)
    return new, n > 0


def _normalise(text: str) -> str:
    return text.translate(_DEVANAGARI_DIGITS).strip().lower()


def parse_date(text: str) -> date:
    """Parse a birth date. Raises ValueError when it cannot be read."""
    s = _normalise(text)
    m = re.fullmatch(r"(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})", s)
    if m:
        return date(int(m[1]), int(m[2]), int(m[3]))
    m = re.fullmatch(r"(\d{1,2})[-/. ](\d{1,2})[-/. ](\d{4})", s)
    if m:
        return date(int(m[3]), int(m[2]), int(m[1]))
    words = re.findall(r"[^\s,/.-]+", s)
    day = year = month = None
    for w in words:
        if w.isdigit():
            if len(w) == 4:
                year = int(w)
            elif day is None:
                day = int(w)
        elif w in MONTHS:
            month = MONTHS[w]
        elif w.rstrip("thsndr") and w[:-2].isdigit():  # 15th, 1st, 22nd
            day = int(w[:-2])
    if day and month and year:
        return date(year, month, day)
    raise ValueError(f"cannot read date {text!r}")


@dataclass(frozen=True)
class ParsedTime:
    value: time
    needs_am_pm: bool  # a bare 12-hour time such as "6:30"


def is_unknown(text: str) -> bool:
    s = _normalise(text)
    return any(u in s for u in UNKNOWN)


def parse_time(text: str) -> ParsedTime:
    """Parse a birth time. Raises ValueError when it cannot be read."""
    s = _normalise(text)
    period = None
    # Longer words first, so "रात्री" is removed whole rather than as "रात".
    groups = ((MORNING, "morning"), (AFTERNOON, "afternoon"),
              (EVENING, "evening"), (NIGHT, "night"))
    for word, name in sorted(((w, n) for ws, n in groups for w in ws), key=lambda x: -len(x[0])):
        s, hit = _remove_word(s, word)
        if hit:
            period = name
    for w in sorted(FILLER, key=len, reverse=True):
        s, _ = _remove_word(s, w)
    m = re.fullmatch(r"\s*(\d{1,2})(?:\s*[:.]\s*(\d{1,2}))?\s*", s)
    if not m:
        raise ValueError(f"cannot read time {text!r}")
    hour, minute = int(m[1]), int(m[2] or 0)
    if minute > 59 or hour > 24:
        raise ValueError(f"cannot read time {text!r}")
    if hour == 24:
        hour = 0
    twenty_four_hour = hour == 0 or hour > 12 or (m[1].startswith("0") and len(m[1]) == 2)

    if period and hour <= 12:
        hour = _apply_period(hour, period)
        return ParsedTime(time(hour, minute), False)
    if twenty_four_hour:
        return ParsedTime(time(hour, minute), False)
    return ParsedTime(time(hour % 12, minute), True)


def _apply_period(hour: int, period: str) -> int:
    if period == "morning":
        return 0 if hour == 12 else hour
    if period == "afternoon":
        return hour if hour == 12 else hour + 12 if hour <= 6 else hour
    if period == "evening":
        return hour if hour == 12 else hour + 12
    # night: 7 to 11 is evening hours, 12 is midnight, 1 to 5 is early morning
    if hour == 12:
        return 0
    return hour + 12 if hour >= 6 else hour


def with_pm(t: time) -> time:
    """The afternoon/evening reading of a bare 12-hour time."""
    return time((t.hour % 12) + 12, t.minute)
