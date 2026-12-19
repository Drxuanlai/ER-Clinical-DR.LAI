import pytest
from modules.score_actionable_v033 import interpret, REF

@pytest.mark.parametrize('score,fragment', [
    (3, 'nặng'), (8,'nặng'), (9,'đáng kể'), (12,'đáng kể'),
    (13,'dưới mức tối đa'), (14,'dưới mức tối đa'),
    (15,'đáp ứng đầy đủ')])
def test_gcs_interpretation_boundary(score, fragment):
    result=interpret('GCS', score)
    assert fragment in result.severity.lower()
    if score==15:
        assert 'không có bằng chứng giảm đáp ứng' in result.meaning.lower()
        assert 'giảm đáp ứng nhẹ' not in result.meaning.lower()

@pytest.mark.parametrize('score,fragment', [
    (0,'không ghi nhận'),(1,'nhẹ'),(4,'nhẹ'),(5,'trung bình'),
    (15,'trung bình'),(16,'trung bình–nặng'),(20,'trung bình–nặng'),
    (21,'rất nặng'),(42,'rất nặng')])
def test_nihss_boundaries(score, fragment):
    assert fragment in interpret('NIHSS',score).severity.lower()

@pytest.mark.parametrize('score,fragment',[(0,'thấp'),(1,'thấp'),(2,'trung bình'),(3,'cao'),(5,'cao')])
def test_curb_boundaries(score,fragment):
    assert fragment in interpret('CURB-65',score).severity.lower()

@pytest.mark.parametrize('name,scores', [
    ('HEART',[(0,'thấp'),(3,'thấp'),(4,'trung gian'),(6,'trung gian'),(7,'cao'),(10,'cao')]),
    ('Wells PE',[(0,'unlikely'),(4,'unlikely'),(4.5,'likely'),(12.5,'likely')]),
    ('Glasgow-Blatchford',[(0,'rất thấp'),(1,'rất thấp'),(2,'không thuộc'),(23,'không thuộc')]),
    ('CHA₂DS₂-VA',[(0,'thấp'),(1,'cân nhắc'),(2,'khuyến nghị'),(8,'khuyến nghị')]),
    ('HAS-BLED',[(0,'rà soát'),(2,'rà soát'),(3,'tăng'),(9,'tăng')]),
    ('qSOFA',[(0,'không đủ'),(1,'không đủ'),(2,'tăng'),(3,'tăng')]),
    ('NEWS2',[(0,'thấp'),(4,'thấp'),(5,'trung bình'),(6,'trung bình'),(7,'cao')]),
])
def test_all_thresholds(name,scores):
    for score, fragment in scores:
        got=interpret(name,score)
        assert fragment in got.severity.lower(), (name,score,got.severity)

@pytest.mark.parametrize('name,score', [
    ('GCS',2),('GCS',16),('NIHSS',43),('NIHSS',-1),('SOFA',25),
    ('HEART',11),('CURB-65',6),('CHA₂DS₂-VA',9),('HAS-BLED',10),
    ('qSOFA',4),('Glasgow-Blatchford',24),('NEWS2',-1),
    ('NIHSS',1.5),('GCS',float('nan')),('HEART',float('inf'))
])
def test_invalid_score_rejected(name,score):
    with pytest.raises(ValueError): interpret(name,score)

def test_score_missing_all_14():
    for name in REF:
        if name == 'PERC':
            assert interpret('PERC',low_pretest=False).severity=='Không đủ điều kiện'
            with pytest.raises(ValueError):
                interpret('PERC',low_pretest=True, any_positive=False, all_checked=False)
            assert 'âm tính' in interpret('PERC',low_pretest=True,any_positive=False,all_checked=True).severity
        else:
            with pytest.raises(ValueError): interpret(name,None)

def test_readable_sources_for_all():
    for name, (source, url) in REF.items():
        assert source and url.startswith('https://')

def test_perc_ui_requires_tri_state():
    from pathlib import Path
    text=Path('ui/scores_panel_v03.py').read_text()
    assert "['Chưa đánh giá', 'Không', 'Có']" in text
    assert 'all_checked=True' in text

@pytest.mark.parametrize('phrase', [
    'wells_reviewed', 'gbs_history_reviewed', 'chads_factors_reviewed', 'hasbled_factors_reviewed'])
def test_missing_binary_assessments_gated(phrase):
    from pathlib import Path
    text=Path('ui/scores_panel_v03.py').read_text()
    assert phrase in text

def test_legacy_does_not_default_normal():
    from pathlib import Path
    text=Path('app.py').read_text()
    assert text.count("index=None,placeholder='Chưa đánh giá'") >= 3
    assert 'không tự mặc định GCS 15' in text
    assert 'không xuất qSOFA' in text
    assert 'không xuất NEWS2' in text
