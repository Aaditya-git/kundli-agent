import tempfile
import unittest
from datetime import date, time
from pathlib import Path

from kundli.wizard import Wizard


def scripted(*answers):
    it = iter(answers)
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return next(it)

    return ask, prompts


class WizardTest(unittest.TestCase):
    def run_wizard(self, *answers):
        ask, prompts = scripted(*answers)
        said = []
        with tempfile.TemporaryDirectory() as d:
            w = Wizard(ask=ask, say=said.append, out_dir=Path(d), today=date(2026, 12, 23))
            chart, path = w.run()
            self.assertTrue(path.exists())
        return chart, prompts, "\n".join(said)

    def test_marathi_flow_asks_am_pm_and_place(self):
        chart, prompts, said = self.run_wizard(
            "2", "Aaditya", "15 ऑगस्ट 1995", "6:30", "1", "Aurangabad", "1", "हो")
        self.assertEqual(chart.birth_time, time(6, 30))
        self.assertEqual(chart.place.state, "Maharashtra")
        self.assertTrue(any("सकाळी की" in p for p in prompts))
        self.assertTrue(any("1) Aurangabad" in p for p in prompts))
        self.assertTrue(any("सकाळी 6:30" in p for p in prompts))  # confirmation
        self.assertIn("मंगळ", said)
        self.assertIn("स्थानात", said)

    def test_hindi_flow_with_retries(self):
        chart, prompts, said = self.run_wizard(
            "1", "", "kal", "15-08-1947", "पता नहीं", "रात 12", "New Delhi", "हाँ")
        self.assertEqual(chart.birth_date, date(1947, 8, 15))
        self.assertEqual(chart.birth_time, time(0, 0))
        self.assertIn("तिथि समझ नहीं आई", said)
        self.assertIn("लग्न और भाव सही नहीं बनेंगे", said)
        self.assertIn("वृषभ", said)

    def test_evening_choice_and_restart(self):
        chart, _, said = self.run_wizard(
            "1", "", "1-1-2000", "7:15", "2", "Pune", "नहीं",
            "", "1-1-2000", "शाम 7:15", "Pune", "हाँ")
        self.assertEqual(chart.birth_time, time(19, 15))
        self.assertIn("फिर से शुरू", said)

    def test_future_date_rejected(self):
        _, _, said = self.run_wizard("1", "", "1-1-2030", "1-1-2000", "18:00", "Pune", "हाँ")
        self.assertIn("भविष्य", said)

    def test_bombay_time_note_in_marathi(self):
        _, _, said = self.run_wizard("2", "", "1-1-1950", "सकाळी 10:00", "Mumbai", "हो")
        self.assertIn("मुंबईची स्वतःची स्थानिक वेळ", said)


if __name__ == "__main__":
    unittest.main()
