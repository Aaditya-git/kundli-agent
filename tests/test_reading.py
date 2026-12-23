import io
import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.cli import main
from kundli.reading import build_reading, parse_at


def run_cli(*args):
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = main(list(args))
    return code, out.getvalue(), err.getvalue()


class ReadingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.chart = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        cls.at = parse_at("2026-12-23", "Asia/Kolkata")

    def test_full_reading(self):
        r = build_reading(self.chart, self.at)
        ids = {f["id"] for f in r["facts"]}
        self.assertIn("yoga.gajakesari", ids)
        self.assertIn("dasha.mahadasha", ids)
        self.assertIn("gochar.tarabala", ids)
        self.assertFalse(r["rules_reviewed"])
        for f in r["facts"]:
            self.assertTrue(f["source"])

    def test_topic_narrows_but_keeps_timing(self):
        full = build_reading(self.chart, self.at)
        career = build_reading(self.chart, self.at, "career")
        self.assertLess(len(career["facts"]), len(full["facts"]))
        ids = {f["id"] for f in career["facts"]}
        self.assertIn("lord.10", ids)
        self.assertIn("dasha.mahadasha", ids)
        self.assertEqual(career["topic"]["house_lords"][10], "saturn")

    def test_bad_topic(self):
        with self.assertRaises(ValueError):
            build_reading(self.chart, self.at, "lottery")

    def test_parse_at(self):
        self.assertEqual(parse_at("2027-01-01", "Asia/Kolkata").hour, 12)
        self.assertEqual(parse_at("2027-01-01 09:30", "Asia/Kolkata").minute, 30)
        self.assertIsNotNone(parse_at(None, "Asia/Kolkata").tzinfo)


class ReadingCliTest(unittest.TestCase):
    def test_reading_json(self):
        code, out, _ = run_cli("reading", "--date", "1947-08-15", "--time", "00:00",
                               "--place", "New Delhi", "--at", "2026-12-23", "--topic", "marriage")
        self.assertEqual(code, 0)
        d = json.loads(out)
        self.assertEqual(d["topic"]["name"], "marriage")
        self.assertEqual(d["chart"]["lagna"]["rashi"], "vrishabha")

    def test_place_json_for_disambiguation(self):
        code, out, _ = run_cli("place", "Aurangabad", "--json")
        d = json.loads(out)
        self.assertTrue(d["ambiguous"])
        self.assertIn("Bihar", {m["state"] for m in d["matches"]})


if __name__ == "__main__":
    unittest.main()
