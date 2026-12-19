import unittest
from modules.abg_advanced import analyze_abg, parse_number

class TestAdvancedABG(unittest.TestCase):
    def test_decimal(self):self.assertEqual(parse_number('7,497','pH'),7.497)
    def test_case_mixed_alkalosis(self):
        r=analyze_abg(7.497,34.8,26.3,150.8,111,k=2.88,lactate=1.43)
        self.assertIn('PHỐI HỢP',r['primary'])
        self.assertAlmostEqual(r['ag']['value'],13.5)
        self.assertEqual(r['compensations'][0]['state'],'BELOW_EXPECTED')
        self.assertEqual(r['compensations'][1]['state'],'ABOVE_EXPECTED')
        self.assertEqual(len(r['alerts']),2)
    def test_hh(self):self.assertAlmostEqual(analyze_abg(7.497,34.8,26.3)['ph_calculated'],7.501,places=2)
    def test_winter(self):
        r=analyze_abg(7.2,24,10)
        self.assertEqual(r['compensations'][0]['low'],21)
        self.assertEqual(r['compensations'][0]['high'],25)
        self.assertEqual(r['compensations'][0]['state'],'WITHIN_EXPECTED')
    def test_respiratory_acidosis(self):
        r=analyze_abg(7.25,60,26)
        self.assertIn('TOAN HÔ HẤP',r['primary'])
    def test_resp_alk(self):
        r=analyze_abg(7.52,28,21)
        self.assertIn('KIỀM HÔ HẤP',r['primary'])
    def test_metabolic_alk(self):
        r=analyze_abg(7.5,45,34)
        self.assertIn('KIỀM CHUYỂN HÓA',r['primary'])
    def test_albumin(self):
        r=analyze_abg(7.497,34.8,26.3,150.8,111,albumin=2)
        self.assertAlmostEqual(r['ag']['corrected'],18.5)
    def test_invalid(self):
        with self.assertRaises(ValueError): parse_number('a','pH')
        with self.assertRaises(ValueError): analyze_abg(7.4,40,24,na=140)
    def test_neutral_ag(self):
        r=analyze_abg(7.4,40,24,140,104)
        self.assertEqual(r['ag']['value'],12)

if __name__=='__main__':unittest.main()
