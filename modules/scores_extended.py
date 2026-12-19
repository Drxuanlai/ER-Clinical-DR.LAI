"""ER Clinical Copilot v0.3: deterministic calculators. Adults only; not clinical decision automation."""
import math


def heart(history, ecg, age, risk_count, known_atherosclerosis, troponin_category):
    """History 0-2; ECG 0-2; age in years; risk factors count; troponin 0/1/2 relative to assay URL."""
    if age < 0 or risk_count < 0:
        raise ValueError('Tuoi va so yeu to nguy co khong hop le')
    return int(history)+int(ecg)+(2 if age>=65 else 1 if age>=45 else 0)+(2 if risk_count>=3 or known_atherosclerosis else 1 if risk_count>=1 else 0)+int(troponin_category)


def wells_pe(dvt_signs, pe_most_likely, hr_gt100, immobilization_or_surgery, prior_vte, hemoptysis, cancer):
    return (3 if dvt_signs else 0)+(3 if pe_most_likely else 0)+(1.5 if hr_gt100 else 0)+(1.5 if immobilization_or_surgery else 0)+(1.5 if prior_vte else 0)+(1 if hemoptysis else 0)+(1 if cancer else 0)


def perc(age, hr, spo2, leg_swelling, hemoptysis, recent_surgery_trauma, prior_vte, hormone_use):
    # PERC is only valid with clinician-confirmed low clinical pretest probability.
    return {'age>=50':age>=50,'HR>=100':hr>=100,'SpO2<95':spo2<95,'unilateral_leg_swelling':bool(leg_swelling),
            'hemoptysis':bool(hemoptysis),'recent_surgery_or_trauma':bool(recent_surgery_trauma),
            'prior_DVT_PE':bool(prior_vte),'exogenous_hormone':bool(hormone_use)}


def gbs(urea_mmol, hb_g_dl, sex, sbp, pulse, melena, syncope, liver, heart_failure):
    if min(urea_mmol,hb_g_dl,sbp,pulse)<0:raise ValueError('Gia tri khong hop le')
    u=6 if urea_mmol>=25 else 4 if urea_mmol>=10 else 3 if urea_mmol>=8 else 2 if urea_mmol>=6.5 else 0
    if sex=='Nam':h=6 if hb_g_dl<10 else 3 if hb_g_dl<12 else 1 if hb_g_dl<13 else 0
    elif sex=='Nu':h=6 if hb_g_dl<10 else 1 if hb_g_dl<12 else 0
    else:raise ValueError('Can biet gioi tinh cho bang hemoglobin GBS')
    bp=3 if sbp<90 else 2 if sbp<100 else 1 if sbp<110 else 0
    return u+h+bp+int(pulse>=100)+int(melena)+2*int(syncope)+2*int(liver)+2*int(heart_failure)


def chads_vasc(age,chf,hypertension,diabetes,stroke_tia,vascular,female):
    if age<0:raise ValueError('Tuoi khong hop le')
    return int(chf)+int(hypertension)+(2 if age>=75 else 1 if age>=65 else 0)+int(diabetes)+2*int(stroke_tia)+int(vascular)+int(female)


def chads_va(age,chf,hypertension,diabetes,stroke_tia,vascular):
    return chads_vasc(age,chf,hypertension,diabetes,stroke_tia,vascular,False)


def has_bled(hypertension, renal, liver, stroke, bleeding, labile_inr, age_over65, antiplatelet_or_nsaid, alcohol):
    return sum(map(int,[hypertension,renal,liver,stroke,bleeding,labile_inr,age_over65,antiplatelet_or_nsaid,alcohol]))


def cockcroft_gault(age,weight_kg,serum_creatinine,sex,units='umol/L'):
    if not (18<=age<=120 and weight_kg>0 and serum_creatinine>0): raise ValueError('Kiem tra tuoi, can nang va creatinin')
    scr=serum_creatinine/88.4 if units=='umol/L' else serum_creatinine
    if scr<=0:raise ValueError('Creatinin khong hop le')
    value=(140-age)*weight_kg/(72*scr)
    return value*(0.85 if sex=='Nu' else 1.)


def osmolarity(na,glucose,urea=None,glucose_unit='mmol/L',urea_unit='mmol/L'):
    if min(na,glucose)<0 or (urea is not None and urea<0):raise ValueError('Gia tri khong hop le')
    g=glucose/18.0182 if glucose_unit=='mg/dL' else glucose
    u=(urea/2.801 if urea_unit=='BUN mg/dL' else urea) if urea is not None else None
    effective=2*na+g
    return {'effective':effective,'calculated':effective+u if u is not None else None}

NIHSS_ITEMS = [
 ('1a','Muc do y thuc',3),('1b','Tra loi hai cau hoi',2),('1c','Lam theo hai lenh',2),
 ('2','Van nhan',2),('3','Thi truong',3),('4','Liet mat',3),
 ('5a','Van dong tay trai',4),('5b','Van dong tay phai',4),('6a','Van dong chan trai',4),('6b','Van dong chan phai',4),
 ('7','That dieu',2),('8','Cam giac',2),('9','Ngon ngu',3),('10','Noi kho',2),('11','Bo quen/khong chu y',2)
]

def nihss_total(entries):
    keys={x[0] for x in NIHSS_ITEMS}
    if set(entries)!=keys:raise ValueError('Chua du 15 muc NIHSS')
    total=0
    for key,_,upper in NIHSS_ITEMS:
        v=entries[key]
        if v is None or not isinstance(v,int) or v<0 or v>upper: raise ValueError('Chua danh gia du NIHSS hoac diem khong hop le')
        total+=v
    return total

SOFA_COMPONENTS=('Ho hap','Dong mau','Gan','Tim mach','Than kinh','Than')
def sofa_total(scores):
    if set(scores)!=set(SOFA_COMPONENTS) or any(v is None or not isinstance(v,int) or v<0 or v>4 for v in scores.values()):
        raise ValueError('SOFA can du 6 thanh phan 0-4, khong mac dinh 0 khi chua danh gia')
    return sum(scores.values())
