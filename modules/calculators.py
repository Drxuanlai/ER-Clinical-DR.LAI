"""Deterministic adult emergency calculations. Research/demo use only."""
from dataclasses import dataclass
from math import isfinite


def _range(name, v, lo, hi):
    if not isinstance(v, (int, float)) or not isfinite(float(v)) or not lo <= v <= hi:
        raise ValueError(f"{name}: giá trị ngoài phạm vi {lo}–{hi}.")


def gcs(eye: int, verbal: int, motor: int) -> int:
    _range('E', eye, 1, 4); _range('V', verbal, 1, 5); _range('M', motor, 1, 6)
    return eye+verbal+motor


def qsofa(rr: float, sbp: float, altered: bool) -> int:
    _range('RR', rr, 0, 100); _range('SBP', sbp, 20, 300)
    return int(rr >= 22) + int(sbp <= 100) + int(altered)


def curb65(confusion: bool, urea_mmol_l: float, rr: float, sbp: float, dbp: float, age: int) -> int:
    _range('Ure',urea_mmol_l,0,100);_range('RR',rr,0,100);_range('SBP',sbp,20,300)
    _range('DBP',dbp,10,200);_range('Tuổi',age,0,120)
    return int(confusion)+int(urea_mmol_l>7)+int(rr>=30)+int(sbp<90 or dbp<=60)+int(age>=65)


def news2(rr: float, spo2: float, oxygen: bool, sbp: float, pulse: float,
          temp: float, alert: bool, scale: int=1):
    for n,v,lo,hi in [('RR',rr,0,100),('SpO2',spo2,0,100),('SBP',sbp,20,300),('Mạch',pulse,0,250),('Nhiệt độ',temp,25,45)]:_range(n,v,lo,hi)
    if scale not in (1,2): raise ValueError('NEWS2 SpO2 scale phải là 1 hoặc 2.')
    rr_s=3 if rr<=8 or rr>=25 else 2 if rr>=21 else 1 if rr<=11 else 0
    if scale==1: sat_s=3 if spo2<=91 else 2 if spo2<=93 else 1 if spo2<=95 else 0
    else:
        sat_s=3 if spo2<=83 else 2 if spo2<=85 else 1 if spo2<=87 else 0
        if oxygen and spo2>=93: sat_s=1 if spo2<=94 else 2 if spo2<=96 else 3
    sbp_s=3 if sbp<=90 or sbp>=220 else 2 if sbp<=100 else 1 if sbp<=110 else 0
    hr_s=3 if pulse<=40 or pulse>=131 else 2 if pulse>=111 else 1 if pulse<=50 or pulse>=91 else 0
    temp_s=3 if temp<=35 else 1 if temp<=36 or temp>=38.1 and temp<=39 else 2 if temp>=39.1 else 0
    parts={'Nhịp thở':rr_s,'SpO₂':sat_s,'Oxy bổ sung':2 if oxygen else 0,
           'HATT':sbp_s,'Mạch':hr_s,'Ý thức':0 if alert else 3,'Nhiệt độ':temp_s}
    return sum(parts.values()),parts


def abg(ph: float,paco2:float,hco3:float,na=None,cl=None,albumin=None):
    _range('pH',ph,6.6,7.9);_range('PaCO2',paco2,5,150);_range('HCO3',hco3,1,60)
    acid='Toan máu' if ph<7.35 else 'Kiềm máu' if ph>7.45 else 'pH trong khoảng tham chiếu'
    results={'ph_state':acid, 'findings':[], 'warnings':[]}
    if ph<7.35:
        if hco3<22: results['findings'].append('Có thành phần toan chuyển hóa')
        if paco2>45:results['findings'].append('Có thành phần toan hô hấp')
    elif ph>7.45:
        if hco3>26: results['findings'].append('Có thành phần kiềm chuyển hóa')
        if paco2<35:results['findings'].append('Có thành phần kiềm hô hấp')
    else:
        if (hco3<22 or hco3>26 or paco2<35 or paco2>45):
            results['warnings'].append('pH gần bình thường không loại trừ rối loạn phối hợp.')
    if hco3<22:
        expected=1.5*hco3+8
        results['winter']=(round(expected-2,1),round(expected+2,1))
        results['winter_interpretation']=('PaCO₂ cao hơn dự kiến: nghi thêm toan hô hấp' if paco2>expected+2 else
            'PaCO₂ thấp hơn dự kiến: nghi thêm kiềm hô hấp' if paco2<expected-2 else 'PaCO₂ trong khoảng bù trừ Winter')
    if na is not None or cl is not None:
        if na is None or cl is None: raise ValueError('Cần đủ Na và Cl để tính AG.')
        _range('Na',na,90,190);_range('Cl',cl,50,150)
        gap=na-cl-hco3
        results['ag']=round(gap,1)
        if albumin is not None:
            _range('Albumin',albumin,0.5,7)
            results['ag_corrected']=round(gap+2.5*(4-albumin),1)
        if hco3<22 and gap>12:
            results['delta_ratio']=round((gap-12)/(24-hco3),2)
            results['warnings'].append('Delta ratio phụ thuộc mốc tham chiếu AG=12, HCO₃=24; cần đối chiếu xét nghiệm địa phương.')
    results['warnings'].append('Kết quả chỉ là sàng lọc thành phần toan–kiềm; bù trừ và bệnh cảnh hỗn hợp cần đánh giá lâm sàng.')
    return results


def infusion_rate(weight_kg:float,drug_mg:float,volume_ml:float,dose_mcg_kg_min:float):
    for n,v,lo,hi in [('Cân nặng',weight_kg,0.1,400),('Lượng thuốc',drug_mg,0.000001,10000),('Thể tích cuối',volume_ml,0.01,2000),('Liều nhập',dose_mcg_kg_min,0,10000)]:_range(n,v,lo,hi)
    concentration=drug_mg*1000/volume_ml
    rate=dose_mcg_kg_min*weight_kg*60/concentration
    return {'concentration_mcg_ml':concentration,'rate_ml_h':rate}


def reverse_dose(weight_kg,drug_mg,volume_ml,rate_ml_h):
    for n,v,lo,hi in [('Cân nặng',weight_kg,0.1,400),('Lượng thuốc',drug_mg,0.000001,10000),('Thể tích cuối',volume_ml,0.01,2000),('Tốc độ',rate_ml_h,0,2000)]:_range(n,v,lo,hi)
    return (rate_ml_h*drug_mg*1000/volume_ml)/(weight_kg*60)
