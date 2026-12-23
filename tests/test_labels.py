import unittest

from kundli import labels
from kundli.grahas import GRAHAS


class LabelsTest(unittest.TestCase):
    def test_every_graha_named_in_both_languages(self):
        for lang in labels.LANGUAGES:
            for key in GRAHAS:
                self.assertTrue(labels.graha(key, lang))

    def test_marathi_spellings(self):
        self.assertEqual(labels.graha("mars", "hi"), "मंगल")
        self.assertEqual(labels.graha("mars", "mr"), "मंगळ")
        self.assertEqual(labels.word("house", "hi"), "भाव")
        self.assertEqual(labels.word("house", "mr"), "स्थान")

    def test_shared_sanskrit_names(self):
        self.assertEqual(labels.rashi(0), "मेष")
        self.assertEqual(labels.rashi(11), "मीन")
        self.assertEqual(labels.nakshatra("pushya"), "पुष्य")

    def test_digits(self):
        self.assertEqual(labels.digits(1947), "१९४७")
        self.assertEqual(labels.digits(12, devanagari=False), "12")

    def test_unknown_language(self):
        with self.assertRaises(ValueError):
            labels.word("title", "ta")


if __name__ == "__main__":
    unittest.main()
