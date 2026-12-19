import pytest
from modules.score_recommendations import guidance

@pytest.mark.parametrize('score,word',[(0,'thấp'),(1,'cân nhắc'),(2,'khuyến nghị'),(8,'khuyến nghị')])
def test_af(score,word): assert word in guidance('CHA₂DS₂-VA',score).meaning

def test_perc_gate():
    assert 'chưa đủ điều kiện' in guidance('PERC',low_pretest=False,any_positive=False).meaning
    assert 'âm tính' in guidance('PERC',low_pretest=True,any_positive=False).meaning
    assert 'dương tính' in guidance('PERC',low_pretest=True,any_positive=True).meaning

def test_gbs():
    assert 'rất thấp' in guidance('Glasgow-Blatchford',1).meaning
    assert 'không thuộc' in guidance('Glasgow-Blatchford',2).meaning

@pytest.mark.parametrize('name', ['GCS','qSOFA','NEWS2','CURB-65','HEART','Wells PE','NIHSS','SOFA','HAS-BLED','CrCl Cockcroft–Gault','Osmolality'])
def test_all_support(name):
    g=guidance(name,2)
    assert g.meaning and g.next_steps and g.cautions

def test_does_not_make_orders():
    for name in ['HEART','PERC','SOFA','NIHSS','Glasgow-Blatchford']:
        g=guidance(name,1,low_pretest=True,any_positive=False)
        assert 'không' in g.cautions.lower()
