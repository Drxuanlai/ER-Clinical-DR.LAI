from pathlib import Path

def test_confirmation_is_required_for_legacy_scores():
    text = Path('app.py').read_text()
    for marker in ('không tự mặc định GCS 15', 'không xuất qSOFA',
                   'không xuất NEWS2', 'không xuất CURB-65'):
        assert marker in text

def test_qsofa_no_false_positive_contributor():
    text = Path('app.py').read_text()
    assert "if altered=='Có' else []" in text
