import math
import unittest

from kundli.earth import true_obliquity
from kundli.lagna import (
    ascendant_tropical,
    house_of,
    lagna,
    local_sidereal_time,
    midheaven_tropical,
    rashi_of_house,
)
from kundli.timescale import Moment


def horizon(m, lon_ecl, lat, lon_east):
    """Altitude and hour angle (degrees) of an ecliptic point, computed
    independently of the ascendant formula."""
    eps = math.radians(true_obliquity(m))
    lam = math.radians(lon_ecl)
    ra = math.atan2(math.sin(lam) * math.cos(eps), math.cos(lam))
    dec = math.asin(math.sin(lam) * math.sin(eps))
    h = math.radians(local_sidereal_time(m, lon_east)) - ra
    phi = math.radians(lat)
    alt = math.asin(math.sin(phi) * math.sin(dec) + math.cos(phi) * math.cos(dec) * math.cos(h))
    return math.degrees(alt), math.degrees(h)


PLACES = {
    "Kanyakumari": (8.08, 77.54),
    "Mumbai": (19.08, 72.88),
    "Pune": (18.52, 73.86),
    "Delhi": (28.61, 77.21),
    "Srinagar": (34.08, 74.80),
    "Sunnyvale": (37.37, -122.04),
}


class LagnaTest(unittest.TestCase):
    def test_ascendant_is_on_eastern_horizon(self):
        for name, (lat, lon) in PLACES.items():
            for hour in range(0, 24, 3):
                m = Moment.from_jd_ut(2460000.5 + hour / 24 + 0.013)
                with self.subTest(place=name, hour=hour):
                    asc = ascendant_tropical(m, lat, lon)
                    alt, h = horizon(m, asc, lat, lon)
                    self.assertAlmostEqual(alt, 0.0, delta=1e-7)
                    self.assertLess(math.sin(math.radians(h)), 0)  # rising, not setting

    def test_midheaven_is_on_meridian(self):
        m = Moment.from_jd_ut(2451545.3)
        mc = midheaven_tropical(m, 73.86)
        _, h = horizon(m, mc, 18.52, 73.86)
        self.assertAlmostEqual(math.sin(math.radians(h)), 0.0, delta=1e-9)
        self.assertGreater(math.cos(math.radians(h)), 0)

    def test_equator_at_zero_sidereal_time(self):
        # When the equinox culminates at the equator, 90 degrees rises.
        m = Moment.from_jd_ut(2451545.0)
        lon = -local_sidereal_time(m, 0.0)
        self.assertAlmostEqual(ascendant_tropical(m, 0.0, lon), 90.0, delta=1e-6)

    def test_all_twelve_rashis_rise_in_a_day(self):
        seen = set()
        for minute in range(0, 24 * 60, 10):
            m = Moment.from_jd_ut(2460000.5 + minute / 1440)
            seen.add(int(lagna(m, 18.52, 73.86) // 30))
        self.assertEqual(seen, set(range(12)))

    def test_polar_rejected(self):
        with self.assertRaises(ValueError):
            ascendant_tropical(Moment.from_jd_ut(2451545.0), 70.0, 20.0)

    def test_whole_sign_houses(self):
        self.assertEqual(house_of(0, 0), 1)
        self.assertEqual(house_of(6, 0), 7)
        self.assertEqual(house_of(0, 11), 2)
        self.assertEqual(rashi_of_house(1, 4), 4)
        self.assertEqual(rashi_of_house(12, 4), 3)
        for lr in range(12):
            for house in range(1, 13):
                self.assertEqual(house_of(rashi_of_house(house, lr), lr), house)


if __name__ == "__main__":
    unittest.main()
