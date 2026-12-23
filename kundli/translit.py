"""Devanagari to Latin transliteration, used for place-name search.

Most Indian places in the gazetteer have only a Latin spelling, so a query
typed in Hindi or Marathi ("पुणे", "औरंगाबाद") is transliterated first, then
both sides are reduced to a loose "skeleton" that ignores the spelling habits
that differ between scripts (long vowels, aspiration, the inherent "a").
"""

from __future__ import annotations

import re
import unicodedata

_VOWELS = {
    "अ": "a", "आ": "aa", "इ": "i", "ई": "ee", "उ": "u", "ऊ": "oo", "ऋ": "ri",
    "ए": "e", "ऐ": "ai", "ओ": "o", "औ": "au", "ऍ": "e", "ऑ": "o",
}
_MATRAS = {
    "ा": "aa", "ि": "i", "ी": "ee", "ु": "u", "ू": "oo", "ृ": "ri",
    "े": "e", "ै": "ai", "ो": "o", "ौ": "au", "ॅ": "e", "ॉ": "o",
}
_CONSONANTS = {
    "क": "k", "ख": "kh", "ग": "g", "घ": "gh", "ङ": "n",
    "च": "ch", "छ": "chh", "ज": "j", "झ": "jh", "ञ": "n",
    "ट": "t", "ठ": "th", "ड": "d", "ढ": "dh", "ण": "n",
    "त": "t", "थ": "th", "द": "d", "ध": "dh", "न": "n",
    "प": "p", "फ": "ph", "ब": "b", "भ": "bh", "म": "m",
    "य": "y", "र": "r", "ल": "l", "ळ": "l", "व": "v",
    "श": "sh", "ष": "sh", "स": "s", "ह": "h",
}
_NUKTA_FORMS = {"क": "q", "ख": "kh", "ग": "g", "ज": "z", "ड": "r", "ढ": "rh", "फ": "f"}
_NUKTA, _VIRAMA = "़", "्"
_SIGNS = {"ं": "n", "ँ": "n", "ः": "h", "ऽ": ""}
_DIGITS = {chr(0x0966 + i): str(i) for i in range(10)}


def has_devanagari(text: str) -> bool:
    return any("\u0900" <= ch <= "\u097F" for ch in text)


def to_latin(text: str) -> str:
    """Transliterate Devanagari to plain Latin, dropping a word-final schwa."""
    text = unicodedata.normalize("NFC", text)
    out: list[str] = []
    i = 0
    while i < len(text):
        ch = text[i]
        if ch in _CONSONANTS:
            sound = _CONSONANTS[ch]
            j = i + 1
            if j < len(text) and text[j] == _NUKTA:
                sound = _NUKTA_FORMS.get(ch, sound)
                j += 1
            nxt = text[j] if j < len(text) else ""
            if nxt in _MATRAS:
                out.append(sound + _MATRAS[nxt])
                j += 1
            elif nxt == _VIRAMA:
                out.append(sound)
                j += 1
            else:
                at_word_end = not nxt or not has_devanagari(nxt) or nxt in _SIGNS and _word_ends(text, j + 1)
                out.append(sound if at_word_end and nxt not in _SIGNS else sound + "a")
            i = j
            continue
        if ch in _VOWELS:
            out.append(_VOWELS[ch])
        elif ch in _SIGNS:
            out.append(_SIGNS[ch])
        elif ch in _DIGITS:
            out.append(_DIGITS[ch])
        elif ch in (_NUKTA, _VIRAMA) or ch in _MATRAS:
            pass
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def _word_ends(text: str, j: int) -> bool:
    return j >= len(text) or not has_devanagari(text[j])


def ascii_fold(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def skeleton(text: str) -> str:
    """Loose matching key: 'Pune', 'पुणे' and 'Poona' style variants collide."""
    if has_devanagari(text):
        text = to_latin(text)
    s = ascii_fold(text).lower()
    s = re.sub(r"[^a-z]", "", s)
    for a, b in (("ee", "i"), ("oo", "u"), ("w", "v"), ("z", "j"), ("q", "k"), ("f", "p")):
        s = s.replace(a, b)
    # Marathi and Hindi "gaon" is written gaav, gaanv or gaon.
    s = re.sub(r"a+n?v|aon", "av", s)
    s = s.replace("h", "")
    s = s[:1] + s[1:].replace("a", "")  # keep a leading vowel: Alattur is not Latur
    return re.sub(r"(.)\1+", r"\1", s)
