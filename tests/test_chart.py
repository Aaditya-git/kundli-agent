import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.cli import main


def arcmin(a, b):
    return abs((a - b + 180) % 360 - 180) * 60


class IndependenceChartTest(unittest.TestCase):
    """India's independence, 1947-08-15 00:00 IST, New Delhi: the most widely
    published chart in jyotish. Lahiri, mean node."""

    @classmethod
    def setUpClass(cls):
        delhi = places.lookup("New Delhi").best
        cls.chart = build_chart(date(1947, 8, 15), time(0, 0), delhi)
        cls.d = cls.chart.to_dict()

    def test_lagna(self):
        self.assertEqual(self.d["lagna"]["rashi"], "vrishabha")
        self.assertLess(arcmin(self.chart.lagna, 30 + 7 + 43 / 60), 5)

    def test_published_positions(self):
        published = {  # rashi, degrees, minutes
            "sun": ("karka", 27, 59), "moon": ("karka", 3, 59),
            "mars": ("mithuna", 7, 27), "mercury": ("karka", 13, 40),
            "jupiter": ("tula", 25, 52), "venus": ("karka", 22, 33),
            "saturn": ("karka", 20, 27), "rahu": ("vrishabha", 5, 4),
            "ketu": ("vrishchika", 5, 4),
        }
        for key, (rashi, deg, minute) in published.items():
            with self.subTest(graha=key):
                g = self.d["grahas"][key]
                self.assertEqual(g["rashi"], rashi)
                self.assertLess(abs(g["degree"] - (deg + minute / 60)) * 60, 2)

    def test_five_grahas_in_third_house(self):
        self.assertEqual(self.chart.occupants(3), ["sun", "moon", "mercury", "venus", "saturn"])

    def test_moon_nakshatra_and_dasha(self):
        self.assertEqual(self.d["grahas"]["moon"]["nakshatra"], "pushya")
        self.assertEqual(self.d["dasha"]["running"][0]["lord"], "saturn")

    def test_json_roundtrip(self):
        text = json.dumps(self.d, ensure_ascii=False)
        self.assertEqual(json.loads(text)["settings"]["ayanamsa"], "lahiri")
        self.assertEqual(len(self.d["houses"]), 12)


class WarningsTest(unittest.TestCase):
    def test_bombay_time_flag(self):
        mumbai = places.lookup("Mumbai").best
        c = build_chart(date(1950, 1, 1), time(10, 0), mumbai)
        self.assertTrue(any("Bombay" in w for w in c.warnings))
        c = build_chart(date(1990, 1, 1), time(10, 0), mumbai)
        self.assertEqual(c.warnings, ())


class CliTest(unittest.TestCase):
    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            code = main(list(args))
        return code, out.getvalue(), err.getvalue()

    def test_chart_text(self):
        code, out, _ = self.run_cli("chart", "--date", "1947-08-15", "--time", "00:00",
                                    "--place", "New Delhi")
        self.assertEqual(code, 0)
        self.assertIn("वृषभ", out)

    def test_chart_json_devanagari_place(self):
        code, out, _ = self.run_cli("chart", "--date", "1995-08-15", "--time", "06:30",
                                    "--place", "पुणे", "--json")
        self.assertEqual(code, 0)
        self.assertEqual(json.loads(out)["place"]["name"].split(",")[0], "Pune")

    def test_ambiguous_place_asks(self):
        code, _, err = self.run_cli("chart", "--date", "1995-08-15", "--time", "06:30",
                                    "--place", "Aurangabad")
        self.assertEqual(code, 2)
        self.assertIn("Bihar", err)


if __name__ == "__main__":
    unittest.main()
