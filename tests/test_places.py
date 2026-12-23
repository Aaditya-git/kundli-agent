import unittest

from kundli import places
from kundli.translit import skeleton, to_latin


class TransliterationTest(unittest.TestCase):
    def test_to_latin(self):
        self.assertEqual(to_latin("पुणे"), "pune")
        self.assertEqual(to_latin("मुंबई"), "munbaee")
        self.assertEqual(to_latin("नागपूर"), "naagapoor")

    def test_skeletons_collide_across_scripts(self):
        pairs = [
            ("पुणे", "Pune"), ("नागपूर", "Nagpur"), ("औरंगाबाद", "Aurangabad"),
            ("लातूर", "Latur"), ("कोल्हापूर", "Kolhapur"), ("वाराणसी", "Varanasi"),
            ("भिलेगाव", "Bhilegaon"), ("महाराष्ट्र", "Maharashtra"),
        ]
        for deva, latin in pairs:
            with self.subTest(deva=deva):
                self.assertEqual(skeleton(deva), skeleton(latin))

    def test_leading_vowel_kept(self):
        self.assertNotEqual(skeleton("Alattur"), skeleton("Latur"))


class LookupTest(unittest.TestCase):
    def assertResolves(self, query, name, state):
        r = places.lookup(query)
        self.assertTrue(r.found, query)
        self.assertFalse(r.ambiguous, query)
        self.assertEqual((r.best.name, r.best.state), (name, state))
        return r.best

    def test_big_cities(self):
        pune = self.assertResolves("Pune", "Pune", "Maharashtra")
        self.assertAlmostEqual(pune.latitude, 18.52, delta=0.05)
        self.assertAlmostEqual(pune.longitude, 73.86, delta=0.05)
        self.assertEqual(pune.tz, "Asia/Kolkata")
        self.assertResolves("Mumbai", "Mumbai", "Maharashtra")
        self.assertResolves("Delhi", "Delhi", "Delhi")

    def test_devanagari_input(self):
        self.assertResolves("पुणे", "Pune", "Maharashtra")
        self.assertResolves("मुंबई", "Mumbai", "Maharashtra")
        self.assertResolves("कोल्हापूर", "Kolhāpur", "Maharashtra")

    def test_old_names(self):
        self.assertResolves("Bombay", "Mumbai", "Maharashtra")
        self.assertResolves("Calcutta", "Kolkata", "West Bengal")
        self.assertResolves("Madras", "Chennai", "Tamil Nadu")
        self.assertResolves("Bangalore", "Bengaluru", "Karnataka")

    def test_misspelling(self):
        r = places.lookup("Nagpure")
        self.assertFalse(r.exact)
        self.assertEqual(r.best.name, "Nagpur")

    def test_ambiguous_name_asks(self):
        r = places.lookup("Aurangabad")
        self.assertTrue(r.ambiguous)
        states = {p.state for p in r.matches}
        self.assertTrue({"Maharashtra", "Bihar"} <= states)

    def test_region_narrows(self):
        self.assertResolves("Aurangabad, Bihar", "Aurangābād", "Bihar")
        r = places.lookup("Aurangabad, Maharashtra")
        self.assertEqual(r.best.state, "Maharashtra")

    def test_full_label_resolves(self):
        # The label printed for a match must find that same match again.
        for label in ("Aurangabad, Aurangabad, Maharashtra", "Aurangābād, Aurangābād, Bihar"):
            with self.subTest(label=label):
                r = places.lookup(label)
                self.assertFalse(r.ambiguous)
                self.assertEqual(r.best.label, label)

    def test_village(self):
        r = places.lookup("Bhilegaon")
        self.assertEqual(r.best.district, "Bid")

    def test_nothing_found(self):
        self.assertFalse(places.lookup("Xqzzyplace").found)


if __name__ == "__main__":
    unittest.main()
