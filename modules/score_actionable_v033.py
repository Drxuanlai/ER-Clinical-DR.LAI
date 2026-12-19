"""Evidence-oriented, conservative ED score interpretations.

This module never calculates a score or authorizes treatment. It only interprets
an already-computed, complete score and optional verified patient inputs.
"""
from dataclasses import dataclass
from typing import Optional
from math import isfinite
from modules.score_recommendations import guidance as base_guidance

@dataclass(frozen=True)
class ActionCard:
    severity: str
    meaning: str
    contributors: tuple[str, ...]
    next_steps: tuple[str, ...]
    red_flags: tuple[str, ...]
    limitations: str
    source_name: str
    source_url: str

REF = {
    'GCS': ('Glasgow Coma Scale – official assessment', 'https://www.glasgowcomascale.org/'),
    'CURB-65': ('NICE NG250, pneumonia, 2025–2026', 'https://www.nice.org.uk/guidance/ng250/chapter/Recommendations'),
    'NIHSS': ('AHA/ASA Acute Ischemic Stroke Guideline 2026', 'https://www.ahajournals.org/doi/10.1161/STR.0000000000000513'),
    'NEWS2': ('RCP NEWS2', 'https://www.rcp.ac.uk/improving-care/resources/national-early-warning-score-news-2/'),
    'HEART': ('ACC/AHA ACS 2025', 'https://www.jacc.org/doi/10.1016/j.jacc.2024.11.009'),
    'Wells PE': ('NICE NG158 – VTE diagnosis', 'https://www.nice.org.uk/guidance/ng158/chapter/recommendations'),
    'PERC': ('NICE NG158 – PE diagnostic pathway', 'https://www.nice.org.uk/guidance/ng158/chapter/recommendations'),
    'qSOFA': ('Surviving Sepsis Campaign', 'https://www.sccm.org/survivingsepsiscampaign/guidelines-and-resources'),
    'SOFA': ('Sepsis-3 / SOFA', 'https://jamanetwork.com/journals/jama/fullarticle/2492881'),
    'Glasgow-Blatchford': ('ACG Upper GI Bleeding Guideline 2021', 'https://journals.lww.com/ajg/fulltext/2021/05000/acg_clinical_guideline__upper_gastrointestinal_and.14.aspx'),
    'CHA₂DS₂-VA': ('ESC AF Guideline 2024', 'https://academic.oup.com/eurheartj/article/45/36/3314/7738779'),
    'HAS-BLED': ('ESC AF Guideline 2024', 'https://academic.oup.com/eurheartj/article/45/36/3314/7738779'),
    'CrCl Cockcroft–Gault': ('NIDDK drug dosing and eGFR', 'https://www.niddk.nih.gov/health-information/professionals/advanced-search/explain-kidney-disease/drug-dosing'),
    'Osmolality': ('ADA/EASD Hyperglycemic Crises Consensus 2024', 'https://diabetesjournals.org/care/article/47/8/1257/156810/Hyperglycemic-Crises-in-Adults-With-Diabetes-A'),
}


def interpret(name: str, score: Optional[float] = None, **ctx) -> ActionCard:
    """Return a score-aware summary; all ctx fields are optional, never inferred."""
    if name not in REF:
        raise ValueError('Unsupported score')
    if name == 'PERC':
        # PERC does not have a numeric risk score. Clinical eligibility and all
        # eight criteria must be established before a negative interpretation.
        if score is not None:
            raise ValueError('PERC is a rule, not a numeric score')
        if ctx.get('low_pretest') is True and ctx.get('any_positive') is not True and (ctx.get('all_checked') is not True or ctx.get('any_positive') is not False):
            raise ValueError('Cannot interpret PERC negative before all criteria are assessed')
    else:
        if score is None or isinstance(score, bool) or not isinstance(score, (int, float)) or not isfinite(score):
            raise ValueError('Incomplete or invalid score must not be interpreted')
        bounds = {'GCS': (3, 15), 'qSOFA': (0, 3), 'NEWS2': (0, 20),
                  'CURB-65': (0, 5), 'HEART': (0, 10), 'Wells PE': (0, 12.5),
                  'NIHSS': (0, 42), 'SOFA': (0, 24), 'Glasgow-Blatchford': (0, 23),
                  'CHA₂DS₂-VA': (0, 8), 'HAS-BLED': (0, 9)}
        if name in bounds:
            lo, hi = bounds[name]
            if not lo <= score <= hi:
                raise ValueError('Score outside the validated scale range')
            if name != 'Wells PE' and score != int(score):
                raise ValueError('Score must be an integer for this scale')
        elif score < 0:
            raise ValueError('Calculated value must not be negative')
    # Keep the backwards-compatible, validated safety language from v0.3.2.
    b = base_guidance(name, score, **ctx)
    severity = 'Kết quả cần đối chiếu lâm sàng'
    meaning = b.meaning
    steps = list(b.next_steps)
    flags = []
    parts = []
    c = ctx.get('contributors') or ()
    for p in c:
        if p:
            parts.append(str(p))
    if name == 'GCS':
        if score == 15:
            severity = 'Đáp ứng đầy đủ theo ba thành phần GCS (E4 V5 M6)'
            meaning = 'GCS 15/15: điểm tối đa, đáp ứng đầy đủ khi khám. Không có bằng chứng giảm đáp ứng theo GCS tại thời điểm này.'
        elif score >= 13:
            severity = 'Đáp ứng dưới mức tối đa (GCS 13–14)'
            meaning = f'GCS {int(score)}/15: giảm ít nhất một thành phần đáp ứng; cần làm rõ nguyên nhân. Trong chấn thương sọ não, 13–15 thuộc nhóm chấn thương nhẹ theo GCS, nhưng không đồng nghĩa trạng thái ý thức bình thường.'
        elif score >= 9:
            severity = 'Giảm đáp ứng đáng kể (GCS 9–12)'
            meaning = f'GCS {int(score)}/15: giảm đáp ứng đáng kể. Trong CHẤN THƯƠNG SỌ NÃO, 9–12 thường thuộc nhóm trung bình; ngoài chấn thương, không được suy mức độ tổn thương chỉ từ điểm.'
        else:
            severity = 'Giảm đáp ứng nặng (GCS 3–8)'
            meaning = f'GCS {int(score)}/15: giảm đáp ứng nặng, cần đánh giá khẩn đường thở và nguyên nhân. Không tự kết luận chỉ định đặt NKQ từ điểm.'
        flags += ['Không bảo vệ được đường thở, giảm thông khí, tụt SpO₂, co giật hoặc ý thức đang xấu đi: đánh giá ABC ngay.',
                  'Không đặt hoặc loại trừ chỉ định đặt nội khí quản chỉ dựa vào một giá trị GCS.']
        steps = ['Đánh giá đường thở/bảo vệ đường thở, SpO₂, thông khí, huyết áp và glucose mao mạch.',
                 'Đánh giá đồng tử, thần kinh khu trú, co giật, thuốc/an thần, ngộ độc và chấn thương theo bệnh cảnh.',
                 'Ghi riêng E/V/M, ghi nguyên nhân không đánh giá được và theo dõi diễn biến.']
    elif name == 'CURB-65':
        severity = 'Nguy cơ tử vong thấp' if score <= 1 else 'Nguy cơ tử vong trung bình' if score == 2 else 'Nguy cơ tử vong cao'
        meaning = ('0–1 điểm: nhóm nguy cơ thấp (ước tính tử vong <3%).' if score <= 1 else
                   '2 điểm: nhóm nguy cơ trung bình (ước tính tử vong 3–15%).' if score == 2 else
                   '3–5 điểm: nhóm nguy cơ cao (ước tính tử vong >15%).')
        steps = ['Đánh giá SpO₂, nhu cầu oxy, nhịp thở, huyết động, dấu sepsis và biến chứng viêm phổi.',
                 'CURB-65 = 2: cân nhắc chăm sóc cấp tính có theo dõi (nội trú/SDEC/virtual ward/hospital-at-home khi phù hợp).' if score == 2 else
                 'CURB-65 ≥3: đánh giá khả năng điều trị nội trú và nhu cầu hồi sức/chăm sóc tích cực.' if score >= 3 else
                 'Nếu cân nhắc ngoại trú, cần bảo đảm ổn định lâm sàng, uống được thuốc, hỗ trợ gia đình và tái khám.',
                 'Đối chiếu ảnh ngực và bệnh đồng mắc, khả năng ăn uống/tuân thủ thuốc, hoàn cảnh xã hội.']
        flags += ['Suy hô hấp, sốc, lú lẫn tiến triển hoặc nghi sepsis có thể cần xử trí khẩn dù CURB-65 thấp.']
    elif name == 'NIHSS':
        severity = 'Không ghi nhận thiếu hụt bằng các mục NIHSS đã chấm' if score == 0 else 'Thiếu hụt nhẹ' if score <= 4 else 'Thiếu hụt mức trung bình' if score <= 15 else 'Thiếu hụt trung bình–nặng' if score <= 20 else 'Thiếu hụt rất nặng'
        meaning = (f'NIHSS {int(score)}/42: {severity.lower()}. ' + ('NIHSS 0 vẫn không loại trừ đột quỵ, nhất là tuần hoàn sau.' if score == 0 else 'Phân nhóm thường dùng: 1–4 / 5–15 / 16–20 / ≥21; không suy chỉ định điều trị từ tổng điểm.'))
        steps = ['Xác định last-known-well, đo glucose ngay, khám dấu thần kinh khu trú và tình trạng chức năng trước biến cố.',
                 'Nếu nghi đột quỵ cấp: kích hoạt stroke pathway, chụp não và đánh giá mạch máu theo quy trình cấp cứu.',
                 'Đánh giá mức độ gây tàn phế, chống chỉ định và hội chẩn đội đột quỵ; ghi NIHSS theo từng mục và thời điểm.']
        flags += ['Đột quỵ tuần hoàn sau hoặc triệu chứng gây tàn phế có thể có NIHSS thấp.',
                  'Không dùng NIHSS đơn độc để xác định cửa sổ hoặc chỉ định tái tưới máu.']
    elif name == 'NEWS2':
        single3 = ctx.get('single_parameter_3') is True
        severity = 'Nguy cơ cao' if score >= 7 else 'Nguy cơ trung bình/cần đánh giá khẩn' if score >= 5 else 'Ngưỡng cảnh báo đơn thông số' if single3 else 'Nguy cơ thấp hơn theo điểm NEWS2'
        meaning = f'NEWS2 {int(score)}: {severity.lower()}.'
        if single3 and score < 5: meaning += ' Có ít nhất một thông số đạt 3 điểm.'
        steps = ['Kiểm tra lại sinh hiệu và diễn biến, so sánh điểm trước đó.',
                 'NEWS2 ≥7: kích hoạt đánh giá lâm sàng khẩn và quy trình đáp ứng mức cao tại cơ sở.' if score >= 7 else
                 'NEWS2 5–6: báo đội điều trị để đánh giá khẩn theo quy trình cơ sở.' if score >= 5 else
                 'Một thông số 3 điểm: đánh giá kịp thời theo quy trình ngay cả khi tổng NEWS2 thấp.' if single3 else
                 'Lập khoảng theo dõi sinh hiệu dựa trên diễn biến và quy trình khoa.']
        flags += ['Người bệnh có biểu hiện suy hô hấp, sốc, thay đổi ý thức mới không được chờ tổng NEWS2 cao.',
                  'SpO₂ Scale 2 chỉ dùng khi đã được xác nhận mục tiêu oxy thích hợp.']
    elif name == 'qSOFA':
        severity = 'Nguy cơ diễn biến xấu tăng (khi nghi nhiễm khuẩn)' if score >= 2 else 'Không đủ để loại trừ sepsis'
        flags.append('Không dùng qSOFA là công cụ sàng lọc duy nhất hoặc để loại trừ nhiễm khuẩn huyết.')
    elif name == 'HEART':
        severity = 'Nhóm điểm thấp' if score <= 3 else 'Nhóm điểm trung gian' if score <= 6 else 'Nhóm điểm cao'
        flags.append('Bất ổn huyết động, ECG nghi thiếu máu cục bộ cấp hoặc triệu chứng nguy cơ cao vượt mọi phân tầng HEART.')
    elif name == 'Wells PE':
        severity = 'PE likely theo cách chia hai mức' if score > 4 else 'PE unlikely theo cách chia hai mức'
        flags.append('Bệnh nhân huyết động không ổn định cần đánh giá PE nguy cơ cao và nguyên nhân sốc theo phác đồ, không chờ điểm.')
    elif name == 'PERC':
        severity = 'Không đủ điều kiện' if ctx.get('low_pretest') is not True else 'PERC dương tính' if ctx.get('any_positive') is True else 'PERC âm tính trong nhóm nguy cơ thấp đã kiểm đủ 8 tiêu chí'
        flags.append('PERC âm tính không được dùng nếu bác sĩ chưa xác nhận xác suất PE thấp.')
    elif name == 'Glasgow-Blatchford':
        severity = 'Nguy cơ rất thấp theo ngưỡng GBS' if score <= 1 else 'Không thuộc nhóm nguy cơ rất thấp'
        flags.append('Sốc hoặc đang xuất huyết hoạt động cần ưu tiên đánh giá/hồi sức bất kể điểm GBS.')
    elif name == 'CHA₂DS₂-VA':
        severity = 'Nhóm nguy cơ thấp theo điểm' if score == 0 else 'Cân nhắc OAC theo ESC' if score == 1 else 'Khuyến nghị OAC nếu phù hợp theo ESC'
        flags.append('Không áp dụng máy móc ở người có van cơ học/hẹp van hai lá vừa–nặng hoặc tình huống cần chỉ định riêng.')
    elif name == 'HAS-BLED':
        severity = 'Nguy cơ chảy máu tăng, cần rà soát' if score >= 3 else 'Rà soát yếu tố nguy cơ có thể điều chỉnh'
        flags.append('HAS-BLED cao không phải là chống chỉ định tuyệt đối của thuốc chống đông.')
    elif name == 'SOFA':
        severity = 'Có rối loạn chức năng cơ quan cần theo dõi theo diễn biến' if score > 0 else 'Điểm bằng 0 tại các thời điểm đã chấm'
        flags.append('SOFA tổng không thay cho đánh giá cấp cứu sốc, tình trạng oxy hóa hoặc thay đổi so với baseline.')
    elif name == 'CrCl Cockcroft–Gault':
        severity = 'CrCl ước tính, không phải liều thuốc'
        flags.append('Trong AKI, creatinin chưa ổn định hoặc cân nặng đặc biệt, ước tính có thể sai đáng kể.')
    elif name == 'Osmolality':
        severity = 'Độ thẩm thấu hiệu dụng tính toán'
        flags.append('Không đồng nhất osmolality hiệu dụng với osmolality toàn phần hoặc osmolar gap.')
    return ActionCard(severity, meaning, tuple(parts), tuple(steps), tuple(flags), b.cautions,
                      REF[name][0], REF[name][1])
