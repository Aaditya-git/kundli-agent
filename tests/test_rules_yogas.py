import unittest
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.rules import yogas

from .fakes import FakeChart, rashi

MESHA, VRISHABHA, MITHUNA, KARKA, SIMHA, KANYA = range(6)
TULA, VRISHCHIKA, DHANU, MAKARA, KUMBHA, MEENA = range(6, 12)


def ids(chart):
    return {f.id: f for f in yogas.evaluate(chart)}


class IndependenceChartYogaTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        cls.y = ids(c)

    def test_gajakesari(self):
        # Moon in Karka, Jupiter in Tula: 4th from the Moon.
        self.assertIn("yoga.gajakesari", self.y)

    def test_sarala(self):
        # 8th lord Jupiter sits in the 6th house.
        self.assertIn("yoga.sarala", self.y)
        self.assertNotIn("yoga.harsha", self.y)

    def test_raja_yoga_sun_mercury(self):
        # Sun (4th lord) with Mercury (5th lord) in Karka.
        self.assertTrue(any(k.startswith("yoga.raja") and "mercury" in k and "sun" in k
                            for k in self.y))

    def test_no_kemadruma(self):
        self.assertNotIn("yoga.kemadruma", self.y)


class BuiltChartYogaTest(unittest.TestCase):
    def test_hamsa(self):
        # Jupiter exalted in Karka in the 4th from a Mesha lagna.
        y = ids(FakeChart(lagna_rashi=MESHA, jupiter=rashi(KARKA, 5)))
        self.assertIn("yoga.hamsa", y)

    def test_no_mahapurusha_outside_kendra(self):
        y = ids(FakeChart(lagna_rashi=MESHA, jupiter=rashi(DHANU, 5)))  # 9th: trikona
        self.assertNotIn("yoga.hamsa", y)

    def test_kemadruma_and_its_cancellation(self):
        # Moon alone in Meena. Mesha (2nd) and Kumbha (12th) hold no counted
        # graha. The others sit in Vrishabha, Simha and Vrishchika, which are
        # not kendras from the Moon (Meena, Mithuna, Kanya, Dhanu).
        lonely = dict(moon=rashi(MEENA), sun=rashi(MESHA), mars=rashi(VRISHABHA),
                      venus=rashi(VRISHABHA, 20), mercury=rashi(SIMHA),
                      saturn=rashi(SIMHA, 20), jupiter=rashi(VRISHCHIKA))
        # Mesha lagna: its kendras (Mesha, Karka, Tula, Makara) are empty too.
        k = ids(FakeChart(lagna_rashi=MESHA, **lonely))["yoga.kemadruma"]
        self.assertEqual(k.rule, "kemadruma")
        self.assertEqual(k.effect, "weak")
        # Simha lagna: Simha, Vrishchika and Vrishabha are kendras, so it is cancelled.
        k = ids(FakeChart(lagna_rashi=SIMHA, **lonely))["yoga.kemadruma"]
        self.assertEqual(k.rule, "kemadruma_bhanga")
        self.assertIn("jupiter", k.statement)
        # A graha in the 2nd from the Moon means no Kemadruma at all.
        y = ids(FakeChart(lagna_rashi=MESHA, **dict(lonely, mars=rashi(MESHA, 20))))
        self.assertNotIn("yoga.kemadruma", y)

    def test_parivartana(self):
        # Sun in Karka (Moon's sign) and Moon in Simha (Sun's sign).
        y = ids(FakeChart(sun=rashi(KARKA), moon=rashi(SIMHA)))
        self.assertIn("parivartana.sun.moon", y)


if __name__ == "__main__":
    unittest.main()
