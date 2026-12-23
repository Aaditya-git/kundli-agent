import unittest
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.rules import dignity

from .fakes import FakeChart, rashi

MESHA, VRISHABHA, MITHUNA, KARKA, SIMHA, KANYA = range(6)
TULA, VRISHCHIKA, DHANU, MAKARA, KUMBHA, MEENA = range(6, 12)


def by_id(facts):
    return {f.id: f for f in facts}


class StateTest(unittest.TestCase):
    def test_exaltation_and_debilitation(self):
        cases = [
            ("sun", MESHA, 10, "exalted"), ("sun", TULA, 10, "debilitated"),
            ("moon", VRISHABHA, 2, "exalted"), ("moon", VRISHCHIKA, 3, "debilitated"),
            ("mars", MAKARA, 28, "exalted"), ("mars", KARKA, 5, "debilitated"),
            ("mercury", KANYA, 10, "exalted"), ("mercury", MEENA, 10, "debilitated"),
            ("jupiter", KARKA, 5, "exalted"), ("jupiter", MAKARA, 5, "debilitated"),
            ("venus", MEENA, 27, "exalted"), ("venus", KANYA, 27, "debilitated"),
            ("saturn", TULA, 20, "exalted"), ("saturn", MESHA, 20, "debilitated"),
        ]
        for graha, r, deg, expected in cases:
            with self.subTest(graha=graha, rashi=r):
                self.assertEqual(dignity.state(graha, r, deg), expected)

    def test_moolatrikona_and_own(self):
        cases = [
            ("sun", SIMHA, 10, "moolatrikona"), ("sun", SIMHA, 25, "own"),
            ("moon", VRISHABHA, 10, "moolatrikona"), ("moon", KARKA, 10, "own"),
            ("mercury", KANYA, 17, "moolatrikona"), ("mercury", KANYA, 25, "own"),
            ("mercury", MITHUNA, 10, "own"), ("mars", MESHA, 5, "moolatrikona"),
            ("mars", MESHA, 20, "own"), ("mars", VRISHCHIKA, 5, "own"),
            ("jupiter", DHANU, 5, "moolatrikona"), ("jupiter", MEENA, 5, "own"),
            ("venus", TULA, 5, "moolatrikona"), ("venus", VRISHABHA, 5, "own"),
            ("saturn", KUMBHA, 5, "moolatrikona"), ("saturn", MAKARA, 5, "own"),
            ("sun", MITHUNA, 10, "other"),
        ]
        for graha, r, deg, expected in cases:
            with self.subTest(graha=graha, rashi=r, degree=deg):
                self.assertEqual(dignity.state(graha, r, deg), expected)


class RelationTest(unittest.TestCase):
    def test_natural(self):
        self.assertEqual(dignity.natural_relation("sun", "saturn"), "enemy")
        self.assertEqual(dignity.natural_relation("moon", "saturn"), "neutral")
        self.assertEqual(dignity.natural_relation("jupiter", "mars"), "friend")
        self.assertEqual(dignity.natural_relation("mercury", "moon"), "enemy")

    def test_compound(self):
        # Mars in Mesha, Jupiter (natural friend) 2nd from it: great friend.
        c = FakeChart(mars=rashi(MESHA), jupiter=rashi(VRISHABHA))
        self.assertEqual(dignity.compound_relation(c, "mars", "jupiter"), "great_friend")
        # Same sign counts as a temporary enemy: natural friend becomes neutral.
        c = FakeChart(mars=rashi(MESHA), jupiter=rashi(MESHA, 20))
        self.assertEqual(dignity.compound_relation(c, "mars", "jupiter"), "neutral")
        # Sun with Saturn (natural enemy) 7th from it: great enemy.
        c = FakeChart(sun=rashi(MESHA), saturn=rashi(TULA))
        self.assertEqual(dignity.compound_relation(c, "sun", "saturn"), "great_enemy")


class NeechaBhangaTest(unittest.TestCase):
    def test_cancelled_by_sign_lord_in_kendra(self):
        # Jupiter debilitated in Makara; Saturn, lord of Makara, in the lagna.
        c = FakeChart(lagna_rashi=MESHA, jupiter=rashi(MAKARA), saturn=rashi(MESHA, 25),
                      moon=rashi(MITHUNA), mars=rashi(SIMHA))
        facts = by_id(dignity.evaluate(c))
        self.assertEqual(facts["dignity.jupiter"].rule, "neecha")
        self.assertIn("neecha_bhanga.jupiter", facts)
        self.assertIn("saturn", facts["neecha_bhanga.jupiter"].statement)

    def test_not_cancelled(self):
        # Sun debilitated in Tula; Venus, Saturn and Mars all out of kendras
        # from both the lagna (Mesha) and the Moon (Mithuna).
        c = FakeChart(lagna_rashi=MESHA, sun=rashi(TULA), moon=rashi(MITHUNA),
                      venus=rashi(VRISHABHA), saturn=rashi(VRISHABHA, 20), mars=rashi(SIMHA))
        facts = by_id(dignity.evaluate(c))
        self.assertEqual(facts["dignity.sun"].rule, "neecha")
        self.assertNotIn("neecha_bhanga.sun", facts)


class IndependenceChartDignityTest(unittest.TestCase):
    def test_published_chart(self):
        c = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        facts = by_id(dignity.evaluate(c))
        self.assertEqual(facts["dignity.moon"].rule, "swakshetra")
        for g in ("mercury", "venus", "saturn"):  # Moon is their natural enemy
            self.assertIn("enemy", facts[f"dignity.{g}"].rule)
        for f in facts.values():
            self.assertFalse(f.reviewed)
            self.assertTrue(str(f.source))


if __name__ == "__main__":
    unittest.main()
