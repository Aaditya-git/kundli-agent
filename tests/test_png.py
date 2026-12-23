import os
import tempfile
import unittest
from datetime import date, time

from kundli import places, png
from kundli.chart import build_chart
from kundli.svg import chart_svg


@unittest.skipUnless(png.available(), "no SVG converter on this machine")
class PngTest(unittest.TestCase):
    def test_renders_png(self):
        chart = build_chart(date(1947, 8, 15), time(0, 0), places.lookup("New Delhi").best)
        with tempfile.TemporaryDirectory() as d:
            out = png.svg_to_png(chart_svg(chart), os.path.join(d, "k.png"))
            data = out.read_bytes()
        self.assertEqual(data[:8], b"\x89PNG\r\n\x1a\n")
        self.assertGreater(len(data), 10_000)


class SizeTest(unittest.TestCase):
    def test_reads_svg_size(self):
        self.assertEqual(png._size('<svg xmlns="x" width="940" height="550">'), (940, 550))


if __name__ == "__main__":
    unittest.main()
