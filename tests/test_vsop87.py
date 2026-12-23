import math
import unittest

from kundli.vsop87 import heliocentric, planets

ARCSEC = math.pi / (180 * 3600)

# Official check values shipped with VSOP87 (file vsop87.chk, version D),
# computed from the full, untruncated series.
CHECK = {
    "earth": {
        2451545.0: (1.7519238681, -0.0000039656, 0.9833276819),
        2415020.0: (1.7391225563, -0.0000005679, 0.9832689778),
    },
    "mercury": {
        2451545.0: (4.4293481036, -0.0527573409, 0.4664714751),
        2415020.0: (3.4851161911, 0.0565906173, 0.4183426275),
    },
    "venus": {
        2451545.0: (3.1870221833, 0.0569782849, 0.7202129253),
        2415020.0: (5.9749622238, -0.0591260014, 0.7274719359),
    },
    "mars": {
        2451545.0: (6.2735389983, -0.0247779824, 1.3912076925),
        2415020.0: (4.9942005211, -0.0271965869, 1.4218777705),
    },
    "jupiter": {
        2451545.0: (0.6334614186, -0.0205001039, 4.9653813154),
        2415020.0: (4.0927527024, 0.0161446618, 5.3850276671),
    },
    "saturn": {
        2451545.0: (0.7980038761, -0.0401984149, 9.1838483715),
        2415020.0: (4.6512836347, 0.0192701409, 10.0668531997),
    },
}


class Vsop87Test(unittest.TestCase):
    def test_all_planets_present(self):
        self.assertEqual(set(planets()), set(CHECK))

    def test_truncated_series_match_official_check_values(self):
        # Truncation must cost under 1 arcsecond and 2e-6 au.
        for planet, by_jd in CHECK.items():
            for jd, (L, B, R) in by_jd.items():
                with self.subTest(planet=planet, jd=jd):
                    l, b, r = heliocentric(planet, (jd - 2451545.0) / 365250)
                    dl = (l - L + math.pi) % (2 * math.pi) - math.pi
                    self.assertLess(abs(dl), 1 * ARCSEC)
                    self.assertLess(abs(b - B), 1 * ARCSEC)
                    self.assertLess(abs(r - R), 2e-6)


if __name__ == "__main__":
    unittest.main()
