"""Phase 2 early preview: dimensional calculations, no treatment recommendations."""
from math import isfinite

def _positive(value, name, allow_zero=False):
    x = float(value)
    if not isfinite(x) or (x < 0 if allow_zero else x <= 0):
        raise ValueError(f'{name} không hợp lệ')
    return x

def calculated_osmolality(na_mmol_l, glucose_mmol_l, urea_mmol_l):
    """Calculated serum osmolality (mmol/L inputs), mOsm/kg approximation."""
    na = _positive(na_mmol_l, 'Na')
    glucose = _positive(glucose_mmol_l, 'Glucose', allow_zero=True)
    urea = _positive(urea_mmol_l, 'Urea', allow_zero=True)
    return 2 * na + glucose + urea

def anion_gap(na_mmol_l, chloride_mmol_l, bicarbonate_mmol_l, albumin_g_dl=None):
    na = _positive(na_mmol_l, 'Na')
    cl = _positive(chloride_mmol_l, 'Cl')
    hc = _positive(bicarbonate_mmol_l, 'HCO3')
    ag = na - cl - hc
    if albumin_g_dl is None:
        return ag, None
    alb = _positive(albumin_g_dl, 'Albumin')
    return ag, ag + 2.5 * (4.0 - alb)

def cockcroft_gault(age_years, weight_kg, scr_mg_dl, female=False):
    """Approximate CrCl; NOT for AKI/unstable Scr, not indexed to 1.73m2."""
    age = _positive(age_years, 'Tuổi')
    mass = _positive(weight_kg, 'Cân nặng')
    scr = _positive(scr_mg_dl, 'Creatinine')
    if age > 140:
        raise ValueError('Tuổi không hợp lệ')
    return (140 - age) * mass * (0.85 if female else 1) / (72 * scr)
