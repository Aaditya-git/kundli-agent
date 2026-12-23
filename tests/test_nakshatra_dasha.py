import unittest

from kundli.dasha import YEARS, balance_years, running, vimshottari
from kundli.nakshatra import NAKSHATRAS, SPAN, nakshatra_of

DAYS = 365.25


class NakshatraTest(unittest.TestCase):
    def test_boundaries(self):
        self.assertEqual(nakshatra_of(0.0).key, "ashwini")
        self.assertEqual(nakshatra_of(0.0).pada, 1)
        self.assertEqual(nakshatra_of(SPAN - 1e-9).key, "ashwini")
        self.assertEqual(nakshatra_of(SPAN - 1e-9).pada, 4)
        self.assertEqual(nakshatra_of(SPAN).key, "bharani")
        self.assertEqual(nakshatra_of(359.9999).key, "revati")
        self.assertEqual(nakshatra_of(360.0).key, "ashwini")

    def test_known_positions(self):
        # Chitra spans 173 deg 20' to 186 deg 40'; 180 is its pada 3.
        n = nakshatra_of(180.0)
        self.assertEqual((n.key, n.pada, n.lord), ("chitra", 3, "mars"))
        # Rohini (40 to 53 deg 20') is ruled by the Moon.
        self.assertEqual(nakshatra_of(45.0).lord, "moon")
        self.assertEqual(nakshatra_of(45.0).name, "रोहिणी")

    def test_27_names(self):
        self.assertEqual(len(NAKSHATRAS), 27)


class DashaTest(unittest.TestCase):
    def test_years_sum_to_120(self):
        self.assertEqual(sum(YEARS.values()), 120)

    def test_balance(self):
        self.assertEqual(balance_years(0.0), ("ketu", 7.0))
        lord, left = balance_years(40.0 + SPAN / 2)  # middle of Rohini
        self.assertEqual(lord, "moon")
        self.assertAlmostEqual(left, 5.0)

    def test_order_and_lengths(self):
        md = vimshottari(0.0, 2451545.0)
        self.assertEqual([p.lord for p in md],
                         ["ketu", "venus", "sun", "moon", "mars",
                          "rahu", "jupiter", "saturn", "mercury"])
        for p in md:
            self.assertAlmostEqual((p.end_jd - p.start_jd) / DAYS, YEARS[p.lord], places=6)
        for a, b in zip(md, md[1:]):
            self.assertAlmostEqual(a.end_jd, b.start_jd, places=6)

    def test_first_dasha_trimmed_to_birth(self):
        birth = 2451545.0
        md = vimshottari(40.0 + SPAN / 2, birth)
        self.assertEqual(md[0].lord, "moon")
        self.assertEqual(md[0].start_jd, birth)
        self.assertAlmostEqual((md[0].end_jd - birth) / DAYS, 5.0, places=6)
        self.assertEqual(md[1].lord, "mars")
        for p in md[0].sub:
            self.assertGreater(p.end_jd, birth)

    def test_classic_antardasha_lengths(self):
        md = vimshottari(0.0, 2451545.0, depth=2)
        venus = md[1]
        self.assertEqual(venus.sub[0].lord, "venus")
        # Venus-Venus: 3 years 4 months.
        self.assertAlmostEqual((venus.sub[0].end_jd - venus.sub[0].start_jd) / DAYS, 20 / 6)
        sun = md[2]
        # Sun-Sun: 0.3 years, about 3 months 18 days.
        self.assertAlmostEqual((sun.sub[0].end_jd - sun.sub[0].start_jd) / DAYS, 0.3)
        for p in md[1:]:
            self.assertAlmostEqual(p.sub[-1].end_jd, p.end_jd, places=6)

    def test_running_chain(self):
        md = vimshottari(0.0, 2451545.0)
        jd = 2451545.0 + 10 * DAYS  # 10 years in: Venus mahadasha, year 3
        chain = running(md, jd)
        self.assertEqual([p.level for p in chain], [1, 2, 3])
        self.assertEqual(chain[0].lord, "venus")
        self.assertTrue(all(p.contains(jd) for p in chain))

    def test_depth_validation(self):
        with self.assertRaises(ValueError):
            vimshottari(0.0, 2451545.0, depth=4)


if __name__ == "__main__":
    unittest.main()
