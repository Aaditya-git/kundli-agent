"""Divisional charts (vargas). Currently the navamsa (D9).

BPHS ch. 6: each rashi is split into 9 navamsas of 3 deg 20'. Counting
starts from Mesha for fire signs, Makara for earth, Tula for air and Karka
for water. That is the same as counting the 108 padas of the zodiac from
Mesha and wrapping every 12, which is how it is computed here.
"""

from __future__ import annotations


def navamsa_rashi(longitude: float) -> int:
    """Navamsa sign index (0 Mesha to 11 Meena) of a sidereal longitude."""
    global_pada = min(int((longitude % 360.0) * 108 / 360), 107)
    return global_pada % 12


def is_vargottama(longitude: float) -> bool:
    """True when the graha sits in the same rashi in D1 and D9."""
    return navamsa_rashi(longitude) == int((longitude % 360.0) // 30)
