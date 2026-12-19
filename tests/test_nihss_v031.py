import unittest
from modules.nihss_guidance import NIHSS_GUIDE, UN_OPTIONS, nihss_options
from modules.scores_extended import NIHSS_ITEMS, nihss_total, chads_va, chads_vasc

class TestScoresV031(unittest.TestCase):
    def test_every_nihss_item_has_all_score_descriptions(self):
        self.assertEqual(set(NIHSS_GUIDE), {item[0] for item in NIHSS_ITEMS})
        for k, _, max_score in NIHSS_ITEMS:
            opts=nihss_options(k)
            self.assertEqual(len(opts), max_score+1)
            self.assertEqual([int(score) for score,_ in opts], list(range(max_score+1)))
            self.assertTrue(all(len(label)>12 for _,label in opts))
    def test_un_only_on_defined_items(self):
        self.assertEqual(set(UN_OPTIONS), {'5a','5b','6a','6b','7','10'})
    def test_nihss_missing_is_not_zero(self):
        entries={k:0 for k,_,_ in NIHSS_ITEMS}
        entries['1a']=None
        with self.assertRaises(ValueError):nihss_total(entries)
    def test_cha_va_age_boundaries(self):
        flags=(False,)*5
        self.assertEqual(chads_va(64,*flags),0)
        self.assertEqual(chads_va(65,*flags),1)
        self.assertEqual(chads_va(75,*flags),2)
    def test_cha_va_vs_vasc_female(self):
        flags=(True,False,True,False,False)
        self.assertEqual(chads_va(65,*flags),3)
        self.assertEqual(chads_vasc(65,*flags,True),4)
if __name__=='__main__':unittest.main()
