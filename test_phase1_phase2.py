from decimal import Decimal
import unittest
from btd_safety import preparation_review, NIC_MODES, REFERENCES
from btd_calculator import calculate
from phase2_calculators import calculated_osmolality, anion_gap, cockcroft_gault

class SafetyTests(unittest.TestCase):
    def test_nicardipine_04_block(self):
        status, msg = preparation_review('Nicardipine', 20, 50, NIC_MODES[0])
        self.assertEqual(status, 'block')
        self.assertIn('0.4', msg)
    def test_nicardipine_concentrate_01(self):
        self.assertEqual(preparation_review('Nicardipine', 10, 100, NIC_MODES[0])[0], 'ok')
    def test_nicardipine_concentrate_02_block(self):
        self.assertEqual(preparation_review('Nicardipine', 10, 50, NIC_MODES[0])[0], 'block')
    def test_nicardipine_premix_02(self):
        self.assertEqual(preparation_review('Nicardipine', 10, 50, NIC_MODES[2])[0], 'ok')
    def test_nicardipine_wrong_premix(self):
        self.assertEqual(preparation_review('Nicardipine', 20, 200, NIC_MODES[2])[0], 'block')
    def test_unknown_prep(self):
        self.assertEqual(preparation_review('Noradrenaline', 4, 50)[0], 'review')
    def test_clevidipine_no_dilution(self):
        self.assertEqual(preparation_review('Clevidipine', 25, 50)[0], 'ok')
        self.assertEqual(preparation_review('Clevidipine', 25, 100)[0], 'block')
    def test_bad_volume(self):
        self.assertEqual(preparation_review('Nicardipine', 10, 0)[0], 'block')
    def test_nicardipine_calculation(self):
        self.assertEqual(calculate('Nicardipine', 10, 100, 1, 5)['result'], Decimal(50))
    def test_sources(self):
        self.assertTrue(all(v.source.startswith('https://') for v in REFERENCES.values()))
    def test_osmolality(self):
        self.assertAlmostEqual(calculated_osmolality(140, 5.5, 5), 290.5)
    def test_ag(self):
        self.assertEqual(anion_gap(140,104,24), (12,None))
    def test_corrected_ag(self):
        self.assertEqual(anion_gap(140,104,24,2), (12,17))
    def test_crcl(self):
        self.assertAlmostEqual(cockcroft_gault(60,60,1), 66.66666666667)
    def test_female_crcl(self):
        self.assertAlmostEqual(cockcroft_gault(60,60,1,True), 56.66666666667)
    def test_invalid(self):
        with self.assertRaises(ValueError): calculated_osmolality(-1,5,5)
        with self.assertRaises(ValueError): cockcroft_gault(60,60,0)

if __name__ == '__main__': unittest.main()
