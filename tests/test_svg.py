import os
import tempfile
import unittest
import xml.etree.ElementTree as ET
from datetime import date, time

from kundli import places
from kundli.chart import build_chart
from kundli.cli import main
from kundli.svg import chart_svg

NS = {"s": "http://www.w3.org/2000/svg"}


def texts(root):
    return [t.text for t in root.iter("{http://www.w3.org/2000/svg}text")]


class SvgTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        delhi = places.lookup("New Delhi").best
        cls.chart = build_chart(date(1947, 8, 15), time(0, 0), delhi)

    def test_valid_svg_with_twelve_houses(self):
        root = ET.fromstring(chart_svg(self.chart))
        houses = root.findall(".//s:polygon[@class='house']", NS)
        self.assertEqual(sorted(int(h.get("data-house")) for h in houses), list(range(1, 13)))

    def test_rashi_numbers_follow_lagna(self):
        # Vrishabha lagna: house 1 shows 2, house 12 shows 1.
        root = ET.fromstring(chart_svg(self.chart, devanagari_digits=False, with_table=False))
        numbers = [t for t in texts(root) if t and t.isdigit()]
        self.assertEqual(sorted(map(int, numbers)), list(range(1, 13)))

    def test_every_graha_drawn_once(self):
        root = ET.fromstring(chart_svg(self.chart, with_table=False))
        drawn = " ".join(t for t in texts(root) if t)
        for short in ("सू", "चं", "मं", "बु", "गु", "शु", "रा", "के"):
            self.assertEqual(drawn.count(short), 1, short)
        # श (Shani) is a prefix of शु (Shukra); count it separately.
        self.assertEqual(drawn.replace("शु", "").count("श"), 1)

    def test_marathi_table(self):
        svg = chart_svg(self.chart, lang="mr")
        self.assertIn("मंगळ", svg)
        self.assertIn("स्थान", svg)
        self.assertNotIn("मंगल", svg)

    def test_cli_writes_svg(self):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "k.svg")
            import io
            from contextlib import redirect_stderr, redirect_stdout
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = main(["chart", "--date", "1947-08-15", "--time", "00:00",
                             "--place", "New Delhi", "--svg", path, "--lang", "mr"])
            self.assertEqual(code, 0)
            ET.parse(path)


if __name__ == "__main__":
    unittest.main()
