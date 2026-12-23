import unittest

from kundli.varga import is_vargottama, navamsa_rashi

MESHA, VRISHABHA, MITHUNA, KARKA, SIMHA, KANYA = range(6)
TULA, VRISHCHIKA, DHANU, MAKARA, KUMBHA, MEENA = range(6, 12)


class NavamsaTest(unittest.TestCase):
    def test_first_navamsa_of_each_element(self):
        # Fire starts at Mesha, earth at Makara, air at Tula, water at Karka.
        expected = {
            MESHA: MESHA, SIMHA: MESHA, DHANU: MESHA,
            VRISHABHA: MAKARA, KANYA: MAKARA, MAKARA: MAKARA,
            MITHUNA: TULA, TULA: TULA, KUMBHA: TULA,
            KARKA: KARKA, VRISHCHIKA: KARKA, MEENA: KARKA,
        }
        for rashi, first in expected.items():
            with self.subTest(rashi=rashi):
                self.assertEqual(navamsa_rashi(rashi * 30 + 1.0), first)

    def test_nine_navamsas_per_sign(self):
        # Mesha runs Mesha to Dhanu; the 9th navamsa is Dhanu.
        signs = [navamsa_rashi(i * 30 / 9 + 0.1) for i in range(9)]
        self.assertEqual(signs, list(range(9)))
        self.assertEqual(navamsa_rashi(29.99), DHANU)

    def test_vargottama(self):
        # Middle navamsas are vargottama for movable, fixed and dual signs:
        # 1st of movable, 5th of fixed, 9th of dual.
        self.assertTrue(is_vargottama(1.0))  # Mesha, 1st navamsa
        self.assertTrue(is_vargottama(30 + 14.0))  # Vrishabha, 5th
        self.assertTrue(is_vargottama(60 + 28.0))  # Mithuna, 9th
        self.assertFalse(is_vargottama(5.0))


if __name__ == "__main__":
    unittest.main()
