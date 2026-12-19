"""Adult arterial blood gas educational interpretation; conservative mixed-disorder detection.
All compensation ranges are approximations, not validated treatment guidance.
"""
from math import log10, isfinite


def parse_number(value, name):
    s = str(value).strip().replace(' ', '').replace(',', '.')
    try:
        x = float(s)
    except (TypeError, ValueError) as exc:
        raise ValueError(f'{name}: vui lòng nhập số hợp lệ (ví dụ 7,497).') from exc
    if not isfinite(x):
        raise ValueError(f'{name}: giá trị phải hữu hạn.')
    return x


def _check(name, x, lo, hi):
    if not lo <= x <= hi:
        raise ValueError(f'{name}: phải trong khoảng {lo}–{hi}. Kiểm tra lại đơn vị và giá trị.')


def _expected(label, measured, center, margin, unit, formula):
    lo, hi = center-margin, center+margin
    state = 'WITHIN_EXPECTED' if lo <= measured <= hi else 'BELOW_EXPECTED' if measured < lo else 'ABOVE_EXPECTED'
    return {'name': label, 'expected': round(center, 2), 'low': round(lo,2), 'high': round(hi,2), 'measured': measured, 'state':state, 'unit':unit, 'formula': formula}


def analyze_abg(ph, paco2, hco3, na=None, cl=None, albumin=None, k=None, lactate=None):
    for n,x,a,b in [('pH',ph,6.6,7.9),('PaCO2',paco2,5,150),('HCO3',hco3,1,60)]: _check(n,x,a,b)
    if (na is None) != (cl is None):
        raise ValueError('Phải nhập cả Na và Cl nếu muốn tính anion gap.')
    for n,x,a,b in [('Na',na,90,200),('Cl',cl,50,160),('Albumin',albumin,0.5,7),('K',k,1,9),('Lactate',lactate,0,30)]:
        if x is not None:_check(n,x,a,b)
    ph_calc = 6.1 + log10(hco3/(0.03*paco2))
    result = {'ph_state':'Kiềm máu' if ph>7.45 else 'Toan máu' if ph<7.35 else 'pH trong khoảng tham chiếu',
        'primary':'CHƯA PHÂN ĐỊNH', 'primary_detail':'', 'compensations':[], 'notes':[], 'alerts':[],
        'ph_calculated':round(ph_calc,3),'ph_delta':round(abs(ph-ph_calc),3)}
    if abs(ph-ph_calc)>0.05:
        result['alerts'].append('pH, PaCO₂ và HCO₃⁻ không khớp Henderson–Hasselbalch (chênh >0,05): kiểm tra lại số liệu/loại HCO₃, thời gian và mẫu trước khi kết luận.')
    # Reference formulas with deliberately explicit clinical assumptions.
    metabolic_alk = _expected('Nếu kiềm chuyển hóa nguyên phát: PaCO₂ dự kiến',paco2, 40+0.7*(hco3-24),5,'mmHg','40 + 0,7 × (HCO₃⁻ − 24) ± 5')
    respiratory_alk_acute = _expected('Nếu kiềm hô hấp cấp: HCO₃⁻ dự kiến',hco3,24-2*(40-paco2)/10,2,'mmol/L','24 − 2 × (40 − PaCO₂)/10 ± 2')
    respiratory_alk_chronic = _expected('Nếu kiềm hô hấp mạn: HCO₃⁻ dự kiến',hco3,24-5*(40-paco2)/10,2,'mmol/L','24 − 5 × (40 − PaCO₂)/10 ± 2')
    metabolic_acid = _expected('Nếu toan chuyển hóa nguyên phát: PaCO₂ dự kiến (Winter)',paco2,1.5*hco3+8,2,'mmHg','1,5 × HCO₃⁻ + 8 ± 2')
    resp_acid_acute = _expected('Nếu toan hô hấp cấp: HCO₃⁻ dự kiến',hco3,24+(paco2-40)/10,2,'mmol/L','24 + 1 × (PaCO₂−40)/10 ± 2')
    resp_acid_chronic = _expected('Nếu toan hô hấp mạn: HCO₃⁻ dự kiến',hco3,24+3.5*(paco2-40)/10,3,'mmol/L','24 + 3,5 × (PaCO₂−40)/10 ± 3')
    if ph>7.45:
        if paco2<35 and hco3>26:
            result['primary']='KIỀM HÔ HẤP + KIỀM CHUYỂN HÓA (PHỐI HỢP)'
            result['primary_detail']='PaCO₂ giảm và HCO₃⁻ tăng cùng góp phần gây kiềm máu; không giải thích được bằng bù trừ đơn thuần.'
            result['compensations']=[metabolic_alk,respiratory_alk_acute,respiratory_alk_chronic]
        elif paco2<40 and hco3<=26:
            result['primary']='NGHI KIỀM HÔ HẤP NGUYÊN PHÁT'
            result['primary_detail']='Thời gian bệnh quyết định đánh giá bù trừ thận cấp/mạn; cần bệnh sử và diễn biến.'
            result['compensations']=[respiratory_alk_acute,respiratory_alk_chronic]
            if hco3>respiratory_alk_acute['high']:
                result['notes'].append('HCO₃⁻ cao hơn mức bù trừ cấp dự kiến: cân nhắc thêm kiềm chuyển hóa.')
        elif hco3>24:
            result['primary']='NGHI KIỀM CHUYỂN HÓA NGUYÊN PHÁT'
            result['primary_detail']='Đánh giá PaCO₂ dự kiến để phát hiện thêm rối loạn hô hấp.'
            result['compensations']=[metabolic_alk]
            if paco2<metabolic_alk['low']:result['notes'].append('PaCO₂ thấp hơn mức bù trừ: nghi thêm kiềm hô hấp.')
            elif paco2>metabolic_alk['high']:result['notes'].append('PaCO₂ cao hơn mức bù trừ: nghi thêm toan hô hấp.')
        else: result['notes'].append('Kiềm máu nhưng chiều biến đổi không điển hình; kiểm tra mẫu, số liệu và bối cảnh.')
    elif ph<7.35:
        if hco3<24 and paco2>40:
            result['primary']='TOAN CHUYỂN HÓA + TOAN HÔ HẤP (PHỐI HỢP)'
            result['primary_detail']='HCO₃⁻ giảm và PaCO₂ tăng cùng gây toan máu.'
            result['compensations']=[metabolic_acid,resp_acid_acute,resp_acid_chronic]
        elif hco3<24:
            result['primary']='NGHI TOAN CHUYỂN HÓA NGUYÊN PHÁT'
            result['primary_detail']='So PaCO₂ đo được với công thức Winter.'
            result['compensations']=[metabolic_acid]
            if paco2>metabolic_acid['high']:result['notes'].append('PaCO₂ cao hơn Winter: nghi thêm toan hô hấp.')
            elif paco2<metabolic_acid['low']:result['notes'].append('PaCO₂ thấp hơn Winter: nghi thêm kiềm hô hấp.')
        elif paco2>40:
            result['primary']='NGHI TOAN HÔ HẤP NGUYÊN PHÁT'
            result['primary_detail']='So HCO₃⁻ với đáp ứng cấp và mạn; cần thời gian bệnh.'
            result['compensations']=[resp_acid_acute,resp_acid_chronic]
        else:result['notes'].append('Toan máu với các biến đổi không điển hình; kiểm tra lại số liệu.')
    else:
        result['primary']='pH GẦN BÌNH THƯỜNG — CHƯA LOẠI TRỪ RỐI LOẠN PHỐI HỢP'
        result['primary_detail']='Đánh giá PaCO₂, HCO₃⁻, AG và diễn biến; không kết luận bình thường chỉ từ pH.'
        if hco3<22:result['compensations']=[metabolic_acid]
        elif hco3>26:result['compensations']=[metabolic_alk]
        if paco2<35: result['compensations'] += [respiratory_alk_acute,respiratory_alk_chronic]
        if paco2>45: result['compensations'] += [resp_acid_acute,resp_acid_chronic]
    if na is not None:
        gap = na-cl-hco3
        gap_c = gap+2.5*(4-albumin) if albumin is not None else None
        result['ag']={'value':round(gap,2),'corrected':round(gap_c,2) if gap_c is not None else None,
            'reference':'Giá trị tham khảo thường khoảng 8–12 mmol/L (không K); tùy labo và phương pháp.',
            'interpretation': ('AG vượt ngưỡng tham khảo 12; cân nhắc anion không đo được, albumin và diễn biến.' if (gap_c if gap_c is not None else gap)>12 else 'AG không tăng rõ theo mốc tham khảo 12; không loại trừ toan chuyển hóa khi albumin thấp hoặc có rối loạn phối hợp.')}
        if albumin is None:result['notes'].append('Chưa có albumin: không thể hiệu chỉnh AG; giá trị sát ngưỡng cần thận trọng.')
        if hco3<24 and (gap_c if gap_c is not None else gap)>12:
            result['notes'].append('Delta ratio chỉ cân nhắc khi thực sự nghi toan chuyển hóa tăng AG; không dùng máy móc trong kiềm máu.')
    if k is not None and k<3.0: result['alerts'].append(f'K⁺ {k:g} mmol/L: hạ kali máu mức đáng chú ý, cần đối chiếu ECG, triệu chứng, xét nghiệm và quy trình xử trí.')
    elif k is not None and k<3.5: result['alerts'].append(f'K⁺ {k:g} mmol/L: hạ kali máu.')
    if na is not None and na>145: result['alerts'].append(f'Na⁺ {na:g} mmol/L: tăng natri máu; đánh giá tình trạng dịch và diễn biến.')
    if lactate is not None and lactate>=2:result['alerts'].append(f'Lactate {lactate:g} mmol/L tăng; đánh giá tưới máu và bối cảnh lâm sàng.')
    return result
