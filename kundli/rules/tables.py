"""Classical tables the rules are built on, each with its source.

Rashi indices: 0 Mesha, 1 Vrishabha, 2 Mithuna, 3 Karka, 4 Simha, 5 Kanya,
6 Tula, 7 Vrishchika, 8 Dhanu, 9 Makara, 10 Kumbha, 11 Meena.

Every table names the text it comes from. Chapter numbers differ between
editions and translations, so sources are given by chapter subject.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Source:
    text: str
    section: str

    def __str__(self) -> str:
        return f"{self.text}, {self.section}"


BPHS = "Brihat Parashara Hora Shastra"
PHALADEEPIKA = "Phaladeepika"

SRC_GRAHA_NATURE = Source(BPHS, "graha guna swarupa (nature of the grahas)")
SRC_FRIENDSHIP = Source(BPHS, "naisargika and tatkalika maitri (natural and temporary friendship)")
SRC_DRISHTI = Source(BPHS, "graha drishti (aspects of the grahas)")
SRC_BHAVA = Source(BPHS, "bhava vichara (judgement of houses)")
SRC_BHAVA_KARAKA = Source(PHALADEEPIKA, "bhava karakas (significators of houses)")
SRC_YOGAKARAKA = Source(BPHS, "yogakaraka (lord of a kendra and a trikona)")
SRC_RAJA_YOGA = Source(BPHS, "raja yoga (kendra and trikona lords together)")
SRC_MAHAPURUSHA = Source(BPHS, "pancha mahapurusha yoga")
SRC_CHANDRA_YOGA = Source(PHALADEEPIKA, "yogas formed from the Moon (Gajakesari, Kemadruma)")
SRC_VIPARITA = Source(PHALADEEPIKA, "viparita raja yoga (Harsha, Sarala, Vimala)")
SRC_NEECHA_BHANGA = Source(PHALADEEPIKA, "neecha bhanga (cancellation of debilitation); "
                           "translations differ on the exact conditions")
SRC_PARIVARTANA = Source(BPHS, "parivartana (exchange of signs)")
SRC_COMBUSTION = Source("Surya Siddhanta", "limits of combustion (asta) from the Sun, "
                        "as used in standard jyotish practice")
SRC_DASHA = Source(BPHS, "dasha phala (results of dashas, general principle)")
SRC_GOCHARA = Source(PHALADEEPIKA, "gochara phala (results of transits from the natal Moon)")
SRC_TARABALA = Source("Muhurta Chintamani", "tarabala (strength of the day's nakshatra)")

GRAHAS7 = ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn")

SIGN_LORD = ("mars", "venus", "mercury", "moon", "sun", "mercury",
             "venus", "mars", "jupiter", "saturn", "saturn", "jupiter")

OWN_SIGNS = {
    "sun": (4,), "moon": (3,), "mars": (0, 7), "mercury": (2, 5),
    "jupiter": (8, 11), "venus": (1, 6), "saturn": (9, 10),
}

# Exaltation rashi and degree of deepest exaltation. Debilitation is the
# opposite rashi, same degree.
EXALTATION = {
    "sun": (0, 10), "moon": (1, 3), "mars": (9, 28), "mercury": (5, 15),
    "jupiter": (3, 5), "venus": (11, 27), "saturn": (6, 20),
}

# Moolatrikona rashi and degree span. Where it shares a sign with exaltation
# (Moon in Vrishabha, Mercury in Kanya), exaltation covers the first degrees.
MOOLATRIKONA = {
    "sun": (4, 0, 20), "moon": (1, 3, 30), "mars": (0, 0, 12), "mercury": (5, 15, 20),
    "jupiter": (8, 0, 10), "venus": (6, 0, 15), "saturn": (10, 0, 20),
}
# Only these two exalt for part of a sign; elsewhere the whole sign counts.
PARTIAL_EXALTATION = {"moon": 3, "mercury": 15}

# Natural friendship: friends, neutrals; the rest are enemies.
NATURAL_FRIENDS = {
    "sun": ({"moon", "mars", "jupiter"}, {"mercury"}),
    "moon": ({"sun", "mercury"}, {"mars", "jupiter", "venus", "saturn"}),
    "mars": ({"sun", "moon", "jupiter"}, {"venus", "saturn"}),
    "mercury": ({"sun", "venus"}, {"mars", "jupiter", "saturn"}),
    "jupiter": ({"sun", "moon", "mars"}, {"saturn"}),
    "venus": ({"mercury", "saturn"}, {"mars", "jupiter"}),
    "saturn": ({"mercury", "venus"}, {"jupiter"}),
}

# Special aspects, counted inclusively from the graha's house. Every graha
# also aspects the 7th.
SPECIAL_ASPECTS = {"mars": (4, 8), "jupiter": (5, 9), "saturn": (3, 10)}

# Combustion limits in degrees from the Sun (retrograde limit where it differs).
COMBUSTION = {"moon": (12, 12), "mars": (17, 17), "mercury": (14, 12),
              "jupiter": (11, 11), "venus": (10, 8), "saturn": (15, 15)}

KENDRA = (1, 4, 7, 10)
TRIKONA = (1, 5, 9)
DUSTHANA = (6, 8, 12)
UPACHAYA = (3, 6, 10, 11)

BHAVA_KARAKA = {
    1: ("sun",), 2: ("jupiter",), 3: ("mars",), 4: ("moon", "mercury"),
    5: ("jupiter",), 6: ("mars", "saturn"), 7: ("venus",), 8: ("saturn",),
    9: ("jupiter", "sun"), 10: ("sun", "mercury", "jupiter", "saturn"),
    11: ("jupiter",), 12: ("saturn",),
}

BHAVA_SIGNIFICATIONS = {
    1: "self, body, temperament, overall life direction",
    2: "wealth, family, speech, food",
    3: "courage, effort, younger siblings, short journeys, communication",
    4: "mother, home, property, vehicles, inner happiness, schooling",
    5: "children, intelligence, higher learning, mantra, past merit (purva punya)",
    6: "enemies, competition, debts, illness, service",
    7: "spouse, marriage, partnerships, business dealings",
    8: "obstacles, sudden events, hidden matters, inheritance",
    9: "dharma, father, guru, fortune, long journeys",
    10: "karma, career, status, authority",
    11: "gains, income, elder siblings, fulfilment of wishes",
    12: "expenses, losses, foreign lands, sleep, moksha",
}

# Topic -> houses to judge, karakas to check. From the bhava significations.
TOPICS = {
    "career": ((10, 6, 2, 11), ("sun", "mercury", "jupiter", "saturn")),
    "wealth": ((2, 11, 5, 9), ("jupiter", "venus")),
    "marriage": ((7, 2, 11, 12), ("venus", "jupiter")),
    "education": ((4, 5, 9, 2), ("mercury", "jupiter")),
    "children": ((5, 9), ("jupiter",)),
    "home": ((4,), ("moon", "mars", "venus")),
    "health": ((1, 6, 8), ("sun", "moon")),
    "travel": ((3, 9, 12), ("rahu", "moon")),
    "father": ((9, 10), ("sun",)),
    "mother": ((4,), ("moon",)),
    "siblings": ((3, 11), ("mars", "jupiter")),
    "spirituality": ((9, 12, 5), ("jupiter", "ketu")),
}

# Transit (gochara) houses counted from the natal Moon that give good results.
GOCHARA_GOOD = {
    "sun": (3, 6, 10, 11), "moon": (1, 3, 6, 7, 10, 11), "mars": (3, 6, 11),
    "mercury": (2, 4, 6, 8, 10, 11), "jupiter": (2, 5, 7, 9, 11),
    "venus": (1, 2, 3, 4, 5, 8, 9, 11, 12), "saturn": (3, 6, 11),
    "rahu": (3, 6, 11), "ketu": (3, 6, 11),
}

# Tarabala: count from the birth nakshatra to the day's, in cycles of 9.
TARAS = (
    ("janma", "जन्म", "mixed"), ("sampat", "संपत्", "good"), ("vipat", "विपत्", "bad"),
    ("kshema", "क्षेम", "good"), ("pratyak", "प्रत्यक्", "bad"), ("sadhana", "साधना", "good"),
    ("naidhana", "नैधन", "bad"), ("mitra", "मित्र", "good"), ("parama_mitra", "परम मित्र", "good"),
)


def debilitation(graha: str) -> tuple[int, float]:
    rashi, degree = EXALTATION[graha]
    return (rashi + 6) % 12, degree


def lord_of_house(house: int, lagna_rashi: int) -> str:
    return SIGN_LORD[(lagna_rashi + house - 1) % 12]


def houses_ruled(graha: str, lagna_rashi: int) -> tuple[int, ...]:
    return tuple(h for h in range(1, 13) if lord_of_house(h, lagna_rashi) == graha)


def count_from(from_rashi: int, to_rashi: int) -> int:
    """Inclusive house count (1 to 12) from one rashi to another."""
    return (to_rashi - from_rashi) % 12 + 1
