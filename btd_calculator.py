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
