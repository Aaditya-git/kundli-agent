import unittest

from kundli import moon
from kundli.timescale import Moment

from .horizons import angle_diff_arcsec, reference


class MoonTest(unittest.TestCase):
    def test_meeus_example_47a(self):
        # 1992 April 12, 0h TD: lambda 133.162655, beta -3.229126,
        # distance 368409.7 km, apparent lambda 133.167265.
        m = Moment.from_jd_tt(2448724.5)
        g = moon.geometric(m)
        self.assertAlmostEqual(g.lon, 133.162655, delta=1e-5)
        self.assertAlmostEqual(g.lat, -3.229126, delta=1e-5)
        self.assertAlmostEqual(g.dist_au * 149597870.7, 368409.7, delta=0.5)
        self.assertAlmostEqual(moon.moon(m).lon, 133.167265, delta=3e-4)

    def test_against_horizons(self):
        worst = 0.0
        for row in reference("moon"):
            with self.subTest(jd=row["jd_ut"]):
                p = moon.moon(Moment.from_jd_ut(row["jd_ut"]))
                err = abs(angle_diff_arcsec(p.lon, row["lon"]))
                worst = max(worst, err)
                self.assertLess(err, 60.0)
                self.assertLess(abs(p.lat - row["lat"]) * 3600, 30.0)
        print(f"\nMoon: worst longitude error vs Horizons {worst:.1f} arcsec")

    def test_nodes(self):
        # The true node swings at most about 1.7 degrees around the mean node.
        m = Moment.from_jd_tt(2448724.5)
        diff = (moon.true_node(m) - moon.mean_node(m) + 180) % 360 - 180
        self.assertLess(abs(diff), 1.8)
        # The node moves backward about 19.3 degrees a year.
        later = Moment.from_jd_tt(2448724.5 + 365.25)
        step = (moon.mean_node(later) - moon.mean_node(m) + 180) % 360 - 180
        self.assertAlmostEqual(step, -19.34, delta=0.05)


if __name__ == "__main__":
    unittest.main()
