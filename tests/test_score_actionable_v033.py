import pytest
from modules.score_actionable_v033 import interpret, REF

@pytest.mark.parametrize('name,score',[(n,3 if n == 'GCS' else 2) for n in REF if n != 'PERC'])
def test_each_tool_has_specific_guidance(name,score):
    r=interpret(name,score)
    assert r.severity and r.meaning and r.next_steps and r.source_url.startswith('https://')
    assert r.limitations

def test_gcs9_context():
    r=interpret('GCS',9,contributors=['E2','V3','M4'])
    assert '9/15' in r.meaning
    assert '9–12' in r.meaning
    assert r.contributors==('E2','V3','M4')
    assert any('đường thở' in s for s in r.next_steps)

def test_curb2_nice():
    r=interpret('CURB-65',2,contributors=['Tuổi 72: +1','HATTr 60: +1'])
    assert '3–15%' in r.meaning
    assert 'nội trú' in ' '.join(r.next_steps)
    assert len(r.contributors)==2

def test_nihss9():
    r=interpret('NIHSS',9)
    assert 'trung bình' in r.severity
    assert 'last-known-well' in ' '.join(r.next_steps)
    assert 'tái tưới' in ' '.join(r.red_flags)

@pytest.mark.parametrize('score,expected',[(1,'thấp'),(2,'trung bình'),(3,'cao'),(5,'cao')])
def test_curb_levels(score,expected):
    assert expected in interpret('CURB-65',score).severity.lower()

@pytest.mark.parametrize('score,expected',[(2,'nhẹ'),(9,'trung bình'),(18,'trung bình–nặng'),(23,'rất nặng')])
def test_nihss_levels(score,expected):
    assert expected in interpret('NIHSS',score).severity.lower()

@pytest.mark.parametrize('score,expected',[(2,'thấp hơn'),(4,'đơn thông số'),(6,'trung bình'),(7,'cao')])
def test_news2_3point(score,expected):
    result=interpret('NEWS2',score,single_parameter_3=(score==4))
    assert expected in result.severity.lower()

def test_incomplete_not_interpreted():
    for name in ['NIHSS','SOFA','CURB-65','GCS']:
        with pytest.raises(ValueError): interpret(name,None)

def test_perc_no_rule_out_without_low_pretest():
    assert interpret('PERC',low_pretest=False,any_positive=False).severity=='Không đủ điều kiện'

def test_legacy_name_wells_normalized_in_ui():
    from pathlib import Path
    text=Path('ui/scores_panel_v03.py').read_text()
    assert "result('Wells PE',score" in text
    assert 'from modules.score_actionable_v033 import interpret' in text
