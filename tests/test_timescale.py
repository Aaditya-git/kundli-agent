import unittest
from datetime import date, datetime, time, timezone

from kundli.timescale import (
    Moment,
    calendar_from_jd,
    delta_t,
    julian_day,
    jd_from_utc,
    moment_from_local,
)


class JulianDayTest(unittest.TestCase):
    # Examples and table values from Meeus, Astronomical Algorithms, ch. 7.
    def test_meeus_examples(self):
        cases = [
            ((2000, 1, 1.5), 2451545.0),
            ((1999, 1, 1.0), 2451179.5),
            ((1987, 1, 27.0), 2446822.5),
            ((1987, 6, 19.5), 2446966.0),
            ((1988, 1, 27.0), 2447187.5),
            ((1988, 6, 19.5), 2447332.0),
            ((1900, 1, 1.0), 2415020.5),
            ((1600, 1, 1.0), 2305447.5),
            ((1957, 10, 4.81), 2436116.31),
        ]
        for args, expected in cases:
            with self.subTest(args=args):
                self.assertAlmostEqual(julian_day(*args), expected, places=6)

    def test_roundtrip(self):
        for jd in (2436116.31, 2451545.0, 2460000.25, 2415020.75):
            with self.subTest(jd=jd):
                back = jd_from_utc(calendar_from_jd(jd).replace(tzinfo=timezone.utc))
                self.assertAlmostEqual(back, jd, places=6)

    def test_julian_calendar_rejected(self):
        with self.assertRaises(ValueError):
            julian_day(1500, 1, 1)


class DeltaTTest(unittest.TestCase):
    def test_reference_values(self):
        # Polynomial anchor values (seconds), Espenak and Meeus.
        self.assertAlmostEqual(delta_t(2000.0), 63.86, places=2)
        self.assertAlmostEqual(delta_t(1950.0), 29.07, places=2)
        self.assertAlmostEqual(delta_t(1975.0), 45.45, places=2)
        self.assertAlmostEqual(delta_t(1900.0), -2.79, places=2)

    def test_is_continuous_at_segment_joins(self):
        for y in (1860, 1900, 1920, 1941, 1961, 1986, 2005, 2050):
            with self.subTest(year=y):
                self.assertLess(abs(delta_t(y - 1e-6) - delta_t(y)), 1.5)


class LocalTimeTest(unittest.TestCase):
    def test_ist(self):
        m = moment_from_local(date(1947, 8, 15), time(0, 0), "Asia/Kolkata")
        self.assertEqual(m.utc, datetime(1947, 8, 14, 18, 30, tzinfo=timezone.utc))
        self.assertEqual(m.warnings, ())

    def test_india_wartime_clock(self):
        # 1942 to 1945 India ran clocks at UTC+6:30.
        m = moment_from_local(date(1943, 6, 1), time(12, 0), "Asia/Kolkata")
        self.assertEqual(m.utc, datetime(1943, 6, 1, 5, 30, tzinfo=timezone.utc))

    def test_tt_is_ahead_of_ut(self):
        m = Moment.from_jd_ut(2451545.0)
        self.assertAlmostEqual((m.jd_tt - m.jd_ut) * 86400, 63.86, places=1)

    def test_dst_gap_warns(self):
        # 2:30 on 2021-03-14 did not exist in New York.
        m = moment_from_local(date(2021, 3, 14), time(2, 30), "America/New_York")
        self.assertTrue(any("did not exist" in w for w in m.warnings))


if __name__ == "__main__":
    unittest.main()
