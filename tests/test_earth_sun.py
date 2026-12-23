import unittest

from kundli import positions
from kundli.earth import (
    apparent_sidereal_time,
    mean_obliquity,
    mean_sidereal_time,
    nutation,
)
from kundli.timescale import Moment

from .horizons import angle_diff_arcsec, reference


class EarthOrientationTest(unittest.TestCase):
    def test_nutation_meeus_example_22a(self):
        # 1987 April 10, 0h TD: dpsi = -3.788", deps = +9.443",
        # mean obliquity 23 26' 27.407".
        m = Moment.from_jd_tt(2446895.5)
        dpsi, deps = nutation(m)
        self.assertAlmostEqual(dpsi * 3600, -3.788, delta=0.5)
        self.assertAlmostEqual(deps * 3600, 9.443, delta=0.1)
        self.assertAlmostEqual(mean_obliquity(m) * 3600, 23 * 3600 + 26 * 60 + 27.407, delta=0.01)

    def test_sidereal_time_meeus_example_12a(self):
        # 1987 April 10, 0h UT: mean 13h10m46.3668s, apparent 13h10m46.1351s.
        m = Moment.from_jd_ut(2446895.5)
        mean_s = mean_sidereal_time(m) / 15 * 3600
        app_s = apparent_sidereal_time(m) / 15 * 3600
        self.assertAlmostEqual(mean_s, 13 * 3600 + 10 * 60 + 46.3668, delta=0.001)
        self.assertAlmostEqual(app_s, 13 * 3600 + 10 * 60 + 46.1351, delta=0.05)


class SunTest(unittest.TestCase):
    def test_against_horizons(self):
        worst = 0.0
        for row in reference("sun"):
            with self.subTest(jd=row["jd_ut"]):
                p = positions.sun(Moment.from_jd_ut(row["jd_ut"]))
                err = abs(angle_diff_arcsec(p.lon, row["lon"]))
                worst = max(worst, err)
                self.assertLess(err, 5.0)
                self.assertLess(abs(p.lat - row["lat"]) * 3600, 2.0)
        print(f"\nSun: worst longitude error vs Horizons {worst:.2f} arcsec")


if __name__ == "__main__":
    unittest.main()
