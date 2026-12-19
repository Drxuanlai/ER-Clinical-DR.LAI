"""Conservative, source-traceable next-step guidance for ER score tools.

Not a prescribing or disposition engine. Numeric thresholds are only used where
explicitly defined for the relevant score; outputs require clinical context.
"""
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Guidance:
    meaning: str
    next_steps: tuple[str, ...]
    cautions: str
    source: str = ''
    source_label: str = ''

SOURCES = {
    'AF': ('https://academic.oup.com/eurheartj/article/45/36/3314/7738779', 'ESC Atrial Fibrillation 2024'),
    'UGIB': ('https://www.esge.com/endoscopic-diagnosis-and-management-of-nonvariceal-upper-gastrointestinal-hemorrhage-esge-update-2021', 'ESGE NVUGIH 2021'),
    'ACS': ('https://www.jacc.org/doi/10.1016/j.jacc.2024.11.009', 'ACC/AHA ACS 2025'),
    'SEPSIS': ('https://survivingsepsis.org/guidelines-and-resources/surviving-sepsis-campaign-adult-guidelines', 'Surviving Sepsis Campaign 2026'),
    'NIHSS': ('https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale', 'NINDS NIHSS'),
    'NEWS2': ('https://www.rcplondon.ac.uk/resources/national-early-warning-score-news-2/', 'RCP NEWS2'),
    'PE': ('https://www.acc.org/Guidelines', 'ACC Clinical Practice Guidelines – PE'),
}

def guidance(name: str, score: Optional[float] = None, **context) -> Guidance:
    """Generate a low-autonomy next-step summary, never an automatic order."""
    if name == 'CHA₂DS₂-VA':
        if score is None: raise ValueError('score required')
        if score == 0: meaning = 'Điểm 0: nguy cơ huyết khối theo thang điểm thấp.'
        elif score == 1: meaning = 'Điểm 1: ESC 2024 khuyến nghị cân nhắc chống đông đường uống (IIa).'
        else: meaning = 'Điểm ≥2: ESC 2024 khuyến nghị chống đông đường uống ở người đủ điều kiện (I).'
        return Guidance(meaning, ('Xác nhận rung nhĩ và đánh giá các yếu tố nguy cơ bổ sung.', 'Đánh giá nguy cơ xuất huyết, chống chỉ định, bệnh van tim, chức năng thận và tương tác trước quyết định dùng thuốc.', 'Tái đánh giá nguy cơ đột quỵ định kỳ.'), 'Không tự kê/chọn liều chống đông từ điểm. Bệnh van hai lá hẹp vừa–nặng, van cơ học, bệnh cơ tim đặc biệt cần cách đánh giá riêng.', *SOURCES['AF'])
    if name == 'Glasgow-Blatchford':
        if score is None: raise ValueError('score required')
        low = score <= 1
        return Guidance('GBS 0–1: nhóm nguy cơ rất thấp theo ESGE/ACG.' if low else 'GBS >1: không thuộc nhóm nguy cơ rất thấp theo ngưỡng GBS 0–1.', ('Đánh giá huyết động, dấu hiệu xuất huyết đang diễn tiến, bệnh đồng mắc và nhu cầu hồi sức.', 'Nếu GBS 0–1 và đáp ứng toàn bộ điều kiện an toàn khác, cân nhắc chiến lược ngoại trú với nội soi theo dõi theo phác đồ địa phương.' if low else 'Đánh giá chỉ định nhập viện, hồi sức và thời điểm nội soi theo tình trạng lâm sàng.'), 'GBS không thay thế đánh giá sốc, nguy cơ tái xuất huyết hoặc quyết định xuất viện.', *SOURCES['UGIB'])
    if name == 'HEART':
        if score is None: raise ValueError('score required')
        level = '0–3: nhóm điểm thấp' if score <= 3 else ('4–6: nhóm điểm trung gian' if score <= 6 else '7–10: nhóm điểm cao')
        return Guidance(f'HEART {level} theo phân nhóm thường dùng.', ('Đối chiếu ECG 12 chuyển đạo và làm ECG lặp lại nếu triệu chứng kéo dài/diễn biến.', 'Áp dụng lộ trình hs-cTn theo loại xét nghiệm, thời điểm khởi phát và phác đồ ACS được thẩm định.', 'Đánh giá dấu hiệu nguy cơ cao và chẩn đoán nguy hiểm khác trước quyết định theo dõi/cho về.'), 'HEART đơn độc không xác nhận hoặc loại trừ ACS; ST chênh có ý nghĩa, bệnh nhân không ổn định hay nguy cơ cao cần đánh giá khẩn.', *SOURCES['ACS'])
    if name == 'HAS-BLED':
        if score is None: raise ValueError('score required')
        return Guidance('HAS-BLED ≥3: tăng nguy cơ xuất huyết cần rà soát kỹ và theo dõi thường xuyên hơn.' if score >= 3 else 'HAS-BLED dưới 3: không đồng nghĩa không có nguy cơ xuất huyết.', ('Rà soát huyết áp không kiểm soát, thuốc NSAID/kháng tiểu cầu, rượu, INR và chức năng gan/thận.', 'Lên kế hoạch tái đánh giá các yếu tố nguy cơ có thể chỉnh sửa.'), 'Không dùng HAS-BLED đơn độc để ngừng hoặc từ chối thuốc chống đông.', *SOURCES['AF'])
    if name == 'NIHSS':
        return Guidance('NIHSS lượng hóa thiếu hụt thần kinh khi 15 mục được khám đúng, không quyết định độc lập điều trị.', ('Xác định thời điểm cuối cùng còn bình thường (last known well), đường huyết, dấu thần kinh khu trú và chẩn đoán phân biệt.', 'Kích hoạt quy trình đột quỵ và chẩn đoán hình ảnh khẩn khi nghi đột quỵ cấp; hội chẩn theo quy trình cơ sở.'), 'NIHSS thấp hoặc 0 không loại trừ đột quỵ, đặc biệt tuần hoàn sau; không suy chỉ định tái thông chỉ từ điểm.', *SOURCES['NIHSS'])
    if name == 'SOFA':
        return Guidance('SOFA mô tả mức độ rối loạn chức năng cơ quan; xu hướng thay đổi có ý nghĩa hơn một số đơn lẻ.', ('Rà lại dữ liệu 6 hệ cơ quan và thời điểm lấy mẫu; so với mức nền khi có.', 'Khi nghi nhiễm khuẩn, đánh giá sepsis, tưới máu, lactate và ổ nhiễm; xử trí theo quy trình cấp cứu phù hợp.'), 'Không dùng SOFA đơn độc để chẩn đoán nhiễm khuẩn huyết, quyết định ICU hoặc đưa tiên lượng cá thể chắc chắn.', *SOURCES['SEPSIS'])
    if name == 'Wells PE':
        if score is None: raise ValueError('score required')
        return Guidance('Wells 2 mức: PE likely (>4)' if score > 4 else 'Wells 2 mức: PE unlikely (≤4)', ('Đánh giá huyết động và dấu hiệu nguy cơ cao trước.', 'Chọn chiến lược D-dimer hoặc hình ảnh dựa trên xác suất trước xét nghiệm, tuổi và phác đồ PE địa phương.'), 'Điểm thấp không loại trừ PE; không dùng PERC nếu chưa xác nhận xác suất lâm sàng thấp.')
    if name == 'PERC':
        low = context.get('low_pretest') is True
        any_positive = context.get('any_positive') is True
        if not low: meaning = 'PERC chưa đủ điều kiện áp dụng: chưa xác nhận xác suất PE lâm sàng thấp.'
        elif any_positive: meaning = 'PERC dương tính: không thể sử dụng quy tắc này để loại trừ PE.'
        else: meaning = 'PERC âm tính trong nhóm xác suất trước xét nghiệm thấp được xác nhận.'
        return Guidance(meaning, ('Nếu không đủ điều kiện hoặc PERC dương, tiếp tục chiến lược PE phù hợp xác suất trước xét nghiệm.', 'Đánh giá riêng bệnh nhân huyết động không ổn định và các dấu hiệu nguy cơ cao.'), 'Không dùng PERC cho nhóm xác suất PE trung bình/cao hoặc thay thế đánh giá lâm sàng.')
    if name == 'GCS':
        return Guidance('GCS phản ánh mức đáp ứng tại thời điểm khám.', ('Ghi E/V/M riêng và theo dõi xu hướng thay đổi.', 'Đánh giá ABC, đường huyết, nguyên nhân giảm ý thức, chấn thương, ngộ độc, co giật hoặc đột quỵ theo bệnh cảnh.'), 'Đường thở không được quyết định chỉ từ một ngưỡng GCS; các mục không đánh giá được phải ghi rõ.')
    if name == 'qSOFA':
        return Guidance('qSOFA ≥2 gợi ý nguy cơ diễn biến xấu cao hơn khi nghi nhiễm khuẩn.' if score is not None and score >= 2 else 'qSOFA thấp không loại trừ nhiễm khuẩn huyết.', ('Ưu tiên NEWS2/NEWS/SIRS và đánh giá toàn cảnh nếu nghi sepsis.', 'Kiểm tra dấu hiệu suy cơ quan, tưới máu và lactate tùy bệnh cảnh.'), 'SSC 2026 không khuyến nghị qSOFA là công cụ sàng lọc sepsis đơn độc.', *SOURCES['SEPSIS'])
    if name == 'NEWS2':
        level = '≥7: nguy cơ lâm sàng cao' if score is not None and score >= 7 else ('5–6: ngưỡng báo động' if score is not None and score >= 5 else 'Theo dõi phù hợp điểm tổng và từng thông số')
        return Guidance('NEWS2 '+level, ('Đối chiếu nguyên tắc kích hoạt/leo thang đáp ứng theo NEWS2 của cơ sở.', 'Đặc biệt kiểm tra một thông số đạt 3 điểm và xu hướng sinh hiệu.'), 'Dùng Scale 2 chỉ khi có chỉ định mục tiêu SpO₂ tương ứng; NEWS2 không thay khám lâm sàng.', *SOURCES['NEWS2'])
    if name == 'CURB-65':
        if score is None: raise ValueError('score required')
        return Guidance('CURB-65 0–1: phân tầng thấp theo điểm' if score <= 1 else ('CURB-65 = 2: mức trung bình' if score == 2 else 'CURB-65 ≥3: mức cao'), ('Đánh giá oxy hóa, huyết động, tình trạng hô hấp và các tiêu chí viêm phổi nặng.', 'Kết hợp điều kiện xã hội, uống thuốc, bệnh đồng mắc trước quyết định nơi điều trị.'), 'CURB-65 không thay thế chỉ định ICU hoặc phác đồ điều trị viêm phổi.')
    if name == 'CrCl Cockcroft–Gault':
        return Guidance('CrCl ước tính để tham khảo điều chỉnh liều thuốc theo hướng dẫn của từng hoạt chất.', ('Đối chiếu cân nặng thích hợp cho công thức, đơn vị creatinin và tuổi.', 'Tra bảng liều được phê duyệt của thuốc cụ thể; xác nhận có AKI hoặc creatinin thay đổi nhanh hay không.'), 'Không áp dụng máy móc cho AKI, thai kỳ, thể trạng đặc biệt; không tự suy liều từ CrCl.')
    if name == 'Osmolality':
        return Guidance('Kết quả là áp lực thẩm thấu tính toán, không phải trị số đo.', ('Đối chiếu glucose, natri, urê và bệnh cảnh tăng đường huyết, mất nước, ngộ độc.', 'Nếu nghi osmolar gap, cần osmolality đo trực tiếp và xem đơn vị.'), 'Không dựa duy nhất vào trị số này để chẩn đoán HHS hoặc ngộ độc rượu độc.')
    raise ValueError(f'Unsupported score: {name}')
