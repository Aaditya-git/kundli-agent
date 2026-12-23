import unittest
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.rules import houses
from kundli.rules.tables import houses_ruled, lord_of_house

from .fakes import FakeChart, rashi

MESHA, VRISHABHA, MITHUNA, KARKA, SIMHA, KANYA = range(6)
TULA, VRISHCHIKA, DHANU, MAKARA, KUMBHA, MEENA = range(6, 12)


class IndependenceChartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        cls.facts = {f.id: f for f in houses.evaluate(cls.c)}

    def test_house_lords_for_vrishabha_lagna(self):
        self.assertEqual(lord_of_house(1, VRISHABHA), "venus")
        self.assertEqual(lord_of_house(10, VRISHABHA), "saturn")
        self.assertEqual(houses_ruled("saturn", VRISHABHA), (9, 10))
        self.assertIn("placed in house 3", self.facts["lord.10"].statement)

    def test_saturn_is_yogakaraka(self):
        self.assertIn("yogakaraka.saturn", self.facts)
        self.assertEqual(len([k for k in self.facts if k.startswith("yogakaraka")]), 1)

    def test_aspects(self):
        # Jupiter in house 6: 7th aspect on 12, special on 10 and 2.
        self.assertEqual(houses.aspected_houses(self.c, "jupiter"), (2, 10, 12))
        # Saturn in house 3: on 5, 9 and 12. Mars in 2: on 5, 8 and 9.
        self.assertEqual(houses.aspected_houses(self.c, "saturn"), (5, 9, 12))
        self.assertEqual(houses.aspected_houses(self.c, "mars"), (5, 8, 9))
        self.assertIn("mars there", self.facts["drishti.jupiter.2"].statement)

    def test_combustion(self):
        # Venus 5.4 and Saturn 7.5 deg from the Sun; Mercury 14.3, just outside 14.
        self.assertIn("asta.venus", self.facts)
        self.assertIn("asta.saturn", self.facts)
        self.assertNotIn("asta.mercury", self.facts)


class RulesOnBuiltChartsTest(unittest.TestCase):
    def test_lord_in_dusthana_is_weak(self):
        # Mesha lagna: 10th lord Saturn placed in Kanya, the 6th house.
        c = FakeChart(lagna_rashi=MESHA, saturn=rashi(KANYA))
        f = {x.id: x for x in houses.evaluate(c)}["lord.10"]
        self.assertEqual(f.effect, "weak")
        self.assertEqual(f.houses, (10, 6))

    def test_retrograde_mercury_uses_tighter_limit(self):
        c = FakeChart(sun=rashi(MESHA, 10), mercury=rashi(MESHA, 23), speeds={"mercury": -1.0})
        self.assertFalse(houses.combust(c, "mercury"))  # 13 deg, retro limit 12
        c = FakeChart(sun=rashi(MESHA, 10), mercury=rashi(MESHA, 23))
        self.assertTrue(houses.combust(c, "mercury"))  # direct limit 14

    def test_nature(self):
        c = FakeChart(sun=rashi(MESHA), moon=rashi(KARKA))  # Moon 90 deg ahead: waxing
        self.assertEqual(houses.nature(c, "moon"), "benefic")
        c = FakeChart(sun=rashi(KARKA), moon=rashi(MESHA))
        self.assertEqual(houses.nature(c, "moon"), "malefic")
        c = FakeChart(mercury=rashi(SIMHA), mars=rashi(SIMHA, 20))
        self.assertEqual(houses.nature(c, "mercury"), "malefic")

    def test_yogakaraka_by_lagna(self):
        for lagna, expected in ((KARKA, "mars"), (SIMHA, "mars"), (TULA, "saturn"),
                                (MAKARA, "venus"), (KUMBHA, "venus")):
            with self.subTest(lagna=lagna):
                c = FakeChart(lagna_rashi=lagna)
                found = [f.grahas[0] for f in houses.evaluate(c) if f.rule == "yogakaraka"]
                self.assertEqual(found, [expected])
        c = FakeChart(lagna_rashi=MESHA)
        self.assertEqual([f for f in houses.evaluate(c) if f.rule == "yogakaraka"], [])


if __name__ == "__main__":
    unittest.main()
