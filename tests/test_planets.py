import unittest

from kundli import positions
from kundli.timescale import Moment

from .horizons import angle_diff_arcsec, reference


class PlanetTest(unittest.TestCase):
    def test_against_horizons(self):
        for name in positions.PLANETS:
            worst = 0.0
            for row in reference(name):
                with self.subTest(planet=name, jd=row["jd_ut"]):
                    p = positions.planet(name, Moment.from_jd_ut(row["jd_ut"]))
                    err = abs(angle_diff_arcsec(p.lon, row["lon"]))
                    worst = max(worst, err)
                    self.assertLess(err, 10.0)
                    self.assertLess(abs(p.lat - row["lat"]) * 3600, 10.0)
            print(f"\n{name}: worst longitude error vs Horizons {worst:.2f} arcsec")

    def test_unknown_planet(self):
        with self.assertRaises(ValueError):
            positions.planet("pluto", Moment.from_jd_ut(2451545.0))


if __name__ == "__main__":
    unittest.main()
