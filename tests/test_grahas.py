import math
import unittest

from kundli import ayanamsa
from kundli.grahas import GRAHAS, all_grahas, graha
from kundli.timescale import J2000, Moment


class AyanamsaTest(unittest.TestCase):
    def test_lahiri_at_j2000(self):
        # 23 deg 51' 25.5" (mean equinox).
        a = ayanamsa.lahiri_mean(Moment.from_jd_tt(J2000))
        self.assertAlmostEqual(a, 23 + 51 / 60 + 25.5 / 3600, delta=1 / 3600)

    def test_lahiri_definition_epoch(self):
        a = ayanamsa.lahiri_mean(Moment.from_jd_tt(2435553.5))
        self.assertAlmostEqual(a, 23.245524743, places=9)

    def test_chitra_sits_at_start_of_tula(self):
        # Spica, J2000 RA 13h25m11.579s, Dec -11 09' 40.75" (Hipparcos).
        ra = math.radians((13 + 25 / 60 + 11.579 / 3600) * 15)
        dec = math.radians(-(11 + 9 / 60 + 40.75 / 3600))
        eps = math.radians(23.4392911)
        lon = math.degrees(math.atan2(
            math.sin(ra) * math.cos(eps) + math.tan(dec) * math.sin(eps), math.cos(ra)))
        sidereal = (lon - ayanamsa.lahiri_mean(Moment.from_jd_tt(J2000))) % 360
        self.assertAlmostEqual(sidereal, 180.0, delta=2 / 60)

    def test_moves_about_50_arcsec_per_year(self):
        a1 = ayanamsa.lahiri_mean(Moment.from_jd_tt(J2000))
        a2 = ayanamsa.lahiri_mean(Moment.from_jd_tt(J2000 + 365.25))
        self.assertAlmostEqual((a2 - a1) * 3600, 50.29, delta=0.05)


class GrahaTest(unittest.TestCase):
    def setUp(self):
        self.m = Moment.from_jd_ut(2451545.0)

    def test_all_nine(self):
        g = all_grahas(self.m)
        self.assertEqual(tuple(g), GRAHAS)

    def test_ketu_opposite_rahu(self):
        g = all_grahas(self.m)
        diff = (g["ketu"].longitude - g["rahu"].longitude) % 360
        self.assertAlmostEqual(diff, 180.0, places=9)
        self.assertTrue(g["rahu"].retrograde and g["ketu"].retrograde)

    def test_sun_and_moon_never_retrograde(self):
        for jd in (2415093.75, 2440423.5, 2451545.0, 2460000.5):
            m = Moment.from_jd_ut(jd)
            self.assertGreater(graha("sun", m).speed, 0.9)
            self.assertGreater(graha("moon", m).speed, 11.0)

    def test_known_retrograde_mercury(self):
        # Mercury was retrograde from 2023 Dec 13 to 2024 Jan 1.
        self.assertTrue(graha("mercury", Moment.from_jd_ut(2460300.5)).retrograde)
        self.assertFalse(graha("mercury", Moment.from_jd_ut(2460330.5)).retrograde)

    def test_rashi_and_degree(self):
        g = all_grahas(self.m)["sun"]
        # Tropical Sun 280.37, Lahiri 23.86: sidereal about 256.5, Dhanu.
        self.assertEqual(g.rashi, 8)
        self.assertAlmostEqual(g.degree_in_rashi, 16.5, delta=0.1)

    def test_bad_input(self):
        with self.assertRaises(ValueError):
            graha("pluto", self.m)
        with self.assertRaises(ValueError):
            graha("sun", self.m, node="osculating")


if __name__ == "__main__":
    unittest.main()
