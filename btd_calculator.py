"""ER Clinical Copilot - infusion arithmetic module (educational, not a prescribing engine)."""
from decimal import Decimal, InvalidOperation
from dataclasses import dataclass
from typing import Optional

@dataclass(frozen=True)
class Drug:
    name: str
    group: str
    unit: str
    concentration_unit: str  # mg or units
    note: str = ""
    fixed_concentration: Optional[Decimal] = None  # in mg/mL

DRUGS = {
    "Noradrenaline": Drug("Noradrenaline", "Vận mạch", "mcg/kg/phút", "mg"),
    "Adrenaline": Drug("Adrenaline", "Vận mạch", "mcg/kg/phút", "mg"),
    "Dopamine": Drug("Dopamine", "Vận mạch / inotrope", "mcg/kg/phút", "mg"),
    "Vasopressin": Drug("Vasopressin", "Vận mạch", "đơn vị/phút", "đơn vị"),
    "Dobutamine": Drug("Dobutamine", "Inotrope", "mcg/kg/phút", "mg"),
    "Milrinone": Drug("Milrinone", "Inotrope", "mcg/kg/phút", "mg"),
    "Nicardipine": Drug("Nicardipine", "Hạ áp", "mg/giờ", "mg", "Chế phẩm và quy trình pha có thể có nồng độ khác nhau."),
    "Nitroglycerin": Drug("Nitroglycerin", "Giãn mạch", "mcg/phút", "mg"),
    "Clevidipine": Drug("Clevidipine", "Hạ áp", "mg/giờ", "mg", "Nhũ tương 0,5 mg/mL, dùng nguyên dạng, không pha loãng; kiểm tra chống chỉ định theo nhãn thuốc.", Decimal("0.5")),
}

def decimal_value(value, field):
    try:
        n = Decimal(str(value).strip())
    except (InvalidOperation, ValueError, AttributeError):
        raise ValueError(f"{field}: cần nhập một số hợp lệ")
    if not n.is_finite():
        raise ValueError(f"{field}: không chấp nhận NaN hoặc vô cực")
    return n

def calculate(drug_name, amount, final_volume_ml, weight_kg, value, direction="dose_to_rate"):
    """Returns concentration and converted value as Decimals. No rounding occurs in the core.

    amount: mg, except vasopressin where it is units; volume: FINAL volume in mL.
    direction: dose_to_rate (value in drug's dose units) or rate_to_dose (mL/hour).
    """
    if drug_name not in DRUGS:
        raise ValueError("Thuốc chưa được hỗ trợ")
    drug = DRUGS[drug_name]
    amount = decimal_value(amount, "Lượng thuốc")
    volume = decimal_value(final_volume_ml, "Thể tích cuối")
    weight = decimal_value(weight_kg, "Cân nặng") if drug.unit == "mcg/kg/phút" else None
    value = decimal_value(value, "Liều hoặc tốc độ")
    if amount <= 0 or volume <= 0 or (weight is not None and weight <= 0):
        raise ValueError("Lượng thuốc, thể tích và cân nặng (nếu áp dụng) phải > 0")
    if value < 0:
        raise ValueError("Liều hoặc tốc độ không được âm")
    concentration = amount / volume
    if drug.fixed_concentration is not None and abs(concentration - drug.fixed_concentration) > Decimal("0.000001"):
        raise ValueError("Clevidipine: chỉ chấp nhận chế phẩm nguyên dạng 0,5 mg/mL; không pha loãng")
    if drug.unit == "mcg/kg/phút":
        factor = weight * Decimal(60) / (concentration * Decimal(1000))
    elif drug.unit == "mcg/phút":
        factor = Decimal(60) / (concentration * Decimal(1000))
    elif drug.unit == "đơn vị/phút":
        factor = Decimal(60) / concentration
    elif drug.unit == "mg/giờ":
        factor = Decimal(1) / concentration
    else:
        raise ValueError("Đơn vị không được hỗ trợ")
    if direction == "dose_to_rate":
        result = value * factor
        result_unit = "mL/giờ"
    elif direction == "rate_to_dose":
        result = value / factor
        result_unit = drug.unit
    else:
        raise ValueError("Chiều tính toán không hợp lệ")
    return {"drug": drug, "concentration": concentration, "result": result,
            "result_unit": result_unit, "amount_unit": drug.concentration_unit,
            "direction": direction}


def dose_table(drug_name, amount, final_volume_ml, weight_kg, doses):
    """Return precise dose -> mL/h rows for user-supplied doses only."""
    if not doses:
        raise ValueError('Cần ít nhất một mức liều đã nhập')
    if len(doses) > 30:
        raise ValueError('Tối đa 30 mức liều')
    rows = []
    for dose in doses:
        r = calculate(drug_name, amount, final_volume_ml, weight_kg, dose)
        rows.append({'dose': decimal_value(dose, 'Mức liều'), 'rate_ml_h': r['result']})
    return rows


def rate_table(drug_name, amount, final_volume_ml, weight_kg, rates):
    """Return mL/h -> dose rows for user-supplied rates only."""
    if not rates:
        raise ValueError('Cần ít nhất một tốc độ đã nhập')
    if len(rates) > 30:
        raise ValueError('Tối đa 30 tốc độ')
    rows = []
    for rate in rates:
        r = calculate(drug_name, amount, final_volume_ml, weight_kg, rate, 'rate_to_dose')
        rows.append({'rate_ml_h': decimal_value(rate, 'Tốc độ'), 'dose': r['result']})
    return rows


def parse_levels(text):
    """Parse comma/semicolon/newline delimited positive decimal values; use dot decimals."""
    if not str(text).strip():
        raise ValueError('Nhập các mức cách nhau bởi dấu chấm phẩy (;)')
    raw = str(text).replace('\n', ';').split(';')
    if len(raw) > 30:
        raise ValueError('Tối đa 30 mức trong một bảng')
    result = [decimal_value(piece.strip(), 'Mức nhập') for piece in raw]
    if any(n < 0 for n in result):
        raise ValueError('Mức nhập không được âm')
    return result


def formula_text(drug_name):
    drug = DRUGS[drug_name]
    if drug.unit == 'mcg/kg/phút':
        return 'mL/giờ = liều (mcg/kg/phút) × cân nặng (kg) × 60 / [nồng độ (mg/mL) × 1000]'
    if drug.unit == 'mcg/phút':
        return 'mL/giờ = liều (mcg/phút) × 60 / [nồng độ (mg/mL) × 1000]'
    if drug.unit == 'đơn vị/phút':
        return 'mL/giờ = liều (đơn vị/phút) × 60 / nồng độ (đơn vị/mL)'
    return 'mL/giờ = liều (mg/giờ) / nồng độ (mg/mL)'
