import unittest
from datetime import date, datetime, time, timezone

from kundli import places
from kundli.chart import build_chart
from kundli.nakshatra import SPAN
from kundli.rules import evaluate, gochar
from kundli.timescale import jd_from_utc

from .fakes import FakeChart, rashi

MESHA, VRISHABHA, MITHUNA, KARKA, SIMHA, KANYA = range(6)
TULA, VRISHCHIKA, DHANU, MAKARA, KUMBHA, MEENA = range(6, 12)

# Saturn is in sidereal Meena through 2026 (it entered in March 2025).
DEC_2026 = jd_from_utc(datetime(2026, 12, 23, 12, tzinfo=timezone.utc))


def ids(facts):
    return {f.id: f for f in facts}


class SadeSatiTest(unittest.TestCase):
    def phase(self, moon_rashi):
        f = ids(gochar.evaluate(FakeChart(moon=rashi(moon_rashi)), DEC_2026))
        return f.get("gochar.sade_sati")

    def test_phases(self):
        self.assertIn("first (rising)", self.phase(MESHA).statement)  # Meena is 12th
        self.assertIn("second (peak)", self.phase(MEENA).statement)
        self.assertIn("third (setting)", self.phase(KUMBHA).statement)
        self.assertIsNone(self.phase(KARKA))


class TarabalaTest(unittest.TestCase):
    def test_cycle(self):
        self.assertEqual(gochar.tara(5, 5)[0], "janma")
        self.assertEqual(gochar.tara(5, 6)[0], "sampat")
        self.assertEqual(gochar.tara(5, 7)[0], "vipat")
        self.assertEqual(gochar.tara(5, 14)[0], "janma")  # 10th repeats the cycle
        self.assertEqual(gochar.tara(5, 4)[0], "parama_mitra")  # 27th
        self.assertEqual(gochar.tara(20, 2)[0], "janma")  # wraps past Revati: the 10th
        self.assertEqual(gochar.tara(0, 6), ("naidhana", "नैधन", "bad"))  # the 7th

    def test_fact_present(self):
        f = ids(gochar.evaluate(FakeChart(moon=SPAN * 3 + 1), DEC_2026))
        self.assertIn("gochar.tarabala", f)


class GocharTest(unittest.TestCase):
    def test_every_graha_has_a_transit_fact(self):
        f = ids(gochar.evaluate(FakeChart(), DEC_2026))
        for g in ("sun", "moon", "mars", "mercury", "jupiter", "venus", "saturn", "rahu", "ketu"):
            self.assertIn(f"gochar.{g}", f)

    def test_saturn_good_in_third_from_moon(self):
        # Natal Moon in Makara: Meena is the 3rd, favourable for Saturn.
        f = ids(gochar.evaluate(FakeChart(moon=rashi(MAKARA)), DEC_2026))
        self.assertEqual(f["gochar.saturn"].effect, "strong")
        f = ids(gochar.evaluate(FakeChart(moon=rashi(KARKA)), DEC_2026))  # 9th: not listed
        self.assertEqual(f["gochar.saturn"].effect, "weak")


class DashaFactsTest(unittest.TestCase):
    def test_running_dasha_facts(self):
        c = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        f = ids(evaluate(c, c.moment.jd_ut + 1))
        self.assertIn("Mahadasha of saturn", f["dasha.mahadasha"].statement)
        self.assertIn("dasha.antardasha", f)
        self.assertIn("dasha.pratyantardasha", f)

    def test_natal_only_without_date(self):
        c = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        self.assertFalse(any(x.id.startswith(("dasha.", "gochar.")) for x in evaluate(c)))


if __name__ == "__main__":
    unittest.main()
