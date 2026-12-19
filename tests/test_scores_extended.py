import unittest
from modules.scores_extended import *
class Tests(unittest.TestCase):
    def test_heart(self):
        self.assertEqual(heart(2,1,69,3,False,2),9)
        self.assertEqual(heart(0,0,35,0,False,0),0)
    def test_wells(self):self.assertEqual(wells_pe(True,False,True,False,False,False,False),4.5)
    def test_perc(self):
        self.assertFalse(any(perc(35,75,99,False,False,False,False,False).values()))
        self.assertTrue(perc(50,75,99,False,False,False,False,False)['age>=50'])
    def test_gbs(self):
        self.assertEqual(gbs(5,14,'Nam',130,80,False,False,False,False),0)
        self.assertEqual(gbs(25,8,'Nam',85,110,True,True,True,True),23)
        self.assertEqual(gbs(7,11,'Nu',105,90,False,False,False,False),4)
    def test_chads(self):
        self.assertEqual(chads_vasc(80,True,True,True,True,True,True),9)
        self.assertEqual(chads_va(80,True,True,True,True,True),8)
    def test_hasbled(self):self.assertEqual(has_bled(True,True,True,True,True,True,True,True,True),9)
    def test_crcl(self):
        self.assertAlmostEqual(cockcroft_gault(65,70,1,'Nam','mg/dL'),72.9166667,places=4)
        self.assertAlmostEqual(cockcroft_gault(65,70,88.4,'Nu','umol/L'),61.9791667,places=4)
    def test_osm(self):
        d=osmolarity(140,90,28,glucose_unit='mg/dL',urea_unit='BUN mg/dL')
        self.assertAlmostEqual(d['effective'],285,delta=.1)
        self.assertAlmostEqual(d['calculated'],295,delta=.1)
    def test_nihss(self):
        self.assertEqual(nihss_total({k:0 for k,_,n in NIHSS_ITEMS}),0)
        self.assertEqual(nihss_total({k:n for k,_,n in NIHSS_ITEMS}),42)
        with self.assertRaises(ValueError):nihss_total({})
    def test_sofa(self):
        self.assertEqual(sofa_total({k:4 for k in SOFA_COMPONENTS}),24)
        with self.assertRaises(ValueError):sofa_total({k:None for k in SOFA_COMPONENTS})
if __name__=='__main__':unittest.main()
