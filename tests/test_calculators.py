import unittest
from modules.calculators import gcs,qsofa,curb65,news2,abg,infusion_rate,reverse_dose
class TestCalculators(unittest.TestCase):
    def test_gcs(self):self.assertEqual(gcs(4,5,6),15);self.assertEqual(gcs(1,1,1),3)
    def test_qsofa(self):self.assertEqual(qsofa(22,100,True),3);self.assertEqual(qsofa(21,101,False),0)
    def test_curb65(self):self.assertEqual(curb65(True,8,30,89,70,65),5);self.assertEqual(curb65(False,7,29,120,80,64),0)
    def test_news2_normal(self):self.assertEqual(news2(16,98,False,120,75,37,True)[0],0)
    def test_news2_hypoxia(self):self.assertEqual(news2(16,91,True,120,75,37,True)[0],5)
    def test_news2_scale2(self):self.assertEqual(news2(16,97,True,120,75,37,True,2)[0],5)
    def test_news2_temp(self):self.assertEqual(news2(16,98,False,120,75,39.1,True)[0],2)
    def test_winter(self):self.assertEqual(abg(7.20,24,10)['winter'],(21.,25.))
    def test_ag(self):self.assertEqual(abg(7.25,30,14,140,104,2)['ag_corrected'],27.)
    def test_vaso(self):self.assertAlmostEqual(infusion_rate(60,4,50,.1)['rate_ml_h'],4.5)
    def test_reverse(self):self.assertAlmostEqual(reverse_dose(60,4,50,4.5),.1)
    def test_bad(self):
        with self.assertRaises(ValueError):infusion_rate(60,4,0,.1)
        with self.assertRaises(ValueError):gcs(0,5,6)
if __name__=='__main__':unittest.main()
