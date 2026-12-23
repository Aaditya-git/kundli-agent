import unittest
from datetime import date, time

from kundli.parse import is_unknown, parse_date, parse_time, with_pm


class DateTest(unittest.TestCase):
    def test_formats(self):
        for text in ("15-08-1995", "15/8/1995", "15.08.1995", "1995-08-15",
                     "15 Aug 1995", "15th August 1995", "15 अगस्त 1995",
                     "१५ ऑगस्ट १९९५", "15 ऑगस्ट, 1995"):
            with self.subTest(text=text):
                self.assertEqual(parse_date(text), date(1995, 8, 15))

    def test_day_before_month(self):
        self.assertEqual(parse_date("03/04/2001"), date(2001, 4, 3))

    def test_invalid(self):
        for text in ("31-02-1995", "kal", "15 1995"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_date(text)


class TimeTest(unittest.TestCase):
    def check(self, text, hh, mm, ask=False):
        r = parse_time(text)
        self.assertEqual((r.value, r.needs_am_pm), (time(hh, mm), ask), text)

    def test_twenty_four_hour(self):
        self.check("18:45", 18, 45)
        self.check("06:30", 6, 30)
        self.check("0:10", 0, 10)

    def test_bare_twelve_hour_asks(self):
        self.check("6:30", 6, 30, ask=True)
        self.check("7", 7, 0, ask=True)

    def test_english_markers(self):
        self.check("6.30 pm", 18, 30)
        self.check("12 am", 0, 0)
        self.check("12 pm", 12, 0)
        self.check("around 6 am", 6, 0)

    def test_hindi(self):
        self.check("सुबह 6:30", 6, 30)
        self.check("शाम 7 बजे", 19, 0)
        self.check("दोपहर 2", 14, 0)
        self.check("रात 11", 23, 0)
        self.check("रात 2", 2, 0)

    def test_marathi(self):
        self.check("सकाळी ६.३०", 6, 30)
        self.check("दुपारी 2", 14, 0)
        self.check("संध्याकाळी 7:15", 19, 15)
        self.check("रात्री 11:20", 23, 20)

    def test_romanised(self):
        self.check("shaam 7", 19, 0)  # "am" inside "shaam" must not mean morning
        self.check("subah 5:45", 5, 45)
        self.check("raat 11", 23, 0)

    def test_invalid(self):
        for text in ("abc", "25:00", "6:75"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                parse_time(text)

    def test_unknown_and_pm(self):
        self.assertTrue(is_unknown("पता नहीं"))
        self.assertTrue(is_unknown("माहित नाही"))
        self.assertEqual(with_pm(time(6, 30)), time(18, 30))


if __name__ == "__main__":
    unittest.main()
