import unittest

import kundli


class PackageTest(unittest.TestCase):
    def test_version(self):
        self.assertEqual(kundli.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
