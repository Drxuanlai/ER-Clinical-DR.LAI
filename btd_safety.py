"""Reference-only infusion preparation/dose metadata, NOT an order set.
All entries are product/context specific. Check local product labels and pharmacy policy.
"""
from dataclasses import dataclass
from decimal import Decimal

@dataclass(frozen=True)
class DoseReference:
    context: str
    starting: str
    titration: str
    source: str
    caveat: str = ""

REFERENCES = {
    'Nicardipine': DoseReference('Người lớn chưa dùng nicardipine uống; điều trị tăng HA IV', '5 mg/giờ', 'Tăng 2,5 mg/giờ mỗi 5–15 phút; tối đa 15 mg/giờ theo nhãn', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b0e2bed3-f928-43ab-a05c-275bedc9856f', 'Mục tiêu HA phụ thuộc bệnh cảnh; tránh hạ nhanh ngoài chỉ định.'),
    'Clevidipine': DoseReference('Người lớn cần kiểm soát tăng HA IV', '1–2 mg/giờ', 'Tăng theo đáp ứng và nhãn chế phẩm; không lấy 21 mg/giờ làm mức tối đa tuyệt đối cho mọi trường hợp', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f9290625-b723-4eda-bab8-a97bef6041f6', 'Nhũ tương lipid, 0,5 mg/mL, không pha loãng; lưu ý chống chỉ định.'),
    'Adrenaline': DoseReference('Hạ HA liên quan sốc nhiễm khuẩn, người lớn (không áp dụng cho ngừng tim hoặc phản vệ IM)', '0,05 mcg/kg/phút (đầu dưới dải trên nhãn)', 'Dải nhãn 0,05–2 mcg/kg/phút; chỉnh theo MAP và đáp ứng', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=60efd409-3555-4182-a68d-1cd7bc0d1bfc', 'Nhãn chế phẩm đề cập cân nặng lý tưởng cho bệnh cảnh này.'),
    'Dopamine': DoseReference('Sốc, người lớn', '2–5 mcg/kg/phút', 'Chỉnh theo huyết động; đánh giá rối loạn nhịp và thiếu máu mô', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=1f306ad2-3606-4525-5a8a-ce78f426c1a2'),
    'Vasopressin': DoseReference('Sốc nhiễm khuẩn còn hạ HA sau dịch và catecholamine', '0,01 đơn vị/phút (nhãn của chế phẩm tham chiếu)', 'Theo đáp ứng và phác đồ; một số phác đồ lâm sàng thường dùng 0,03 đơn vị/phút', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=53372911-5a55-dfac-e063-6394a90ae2f6', 'Sốc sau mổ tim có liều bắt đầu khác; không áp dụng một liều cho mọi loại sốc.'),
    'Noradrenaline': DoseReference('Tình trạng hạ HA cấp, người lớn; nhãn sản phẩm truyền sẵn', '8–12 mcg/phút THEO NHÃN (không phải mcg/kg/phút)', 'Chỉnh theo đáp ứng huyết động', 'https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=6363e9b4-29df-4553-904d-a563e5adda6e', 'Máy tính hiện dùng mcg/kg/phút. Không chép số 8–12 vào trường mcg/kg/phút; cần chuyển đổi theo cân nặng và quy trình.'),
}

PREP_NOTES = {
    'Nicardipine': ('Lọ đậm đặc yêu cầu pha loãng: nhãn tham chiếu 0,1 mg/mL (ví dụ 10 mg đủ 100 mL, nếu chế phẩm tương ứng cho phép).',
                   'Một số túi pha sẵn có 0,1 hoặc 0,2 mg/mL, dùng nguyên dạng. Không xem 0,2 mg/mL là nồng độ pha được phép cho mọi lọ.',
                   'Không tương hợp NaHCO3 5% hoặc Lactated Ringer theo nhãn lọ tham chiếu.'),
    'Clevidipine': ('Nhũ tương lipid 0,5 mg/mL: KHÔNG pha loãng.',),
}

NIC_MODES = ('Lọ đậm đặc cần pha (theo nhãn 0,1 mg/mL)', 'Túi pha sẵn 0,1 mg/mL', 'Túi pha sẵn 0,2 mg/mL', 'Chế phẩm khác / chưa xác minh')

def preparation_review(drug_name, amount, volume, nic_mode=None):
    """Return status and message. Unknown concentrations are NOT automatically authorized."""
    try:
        a, v = Decimal(str(amount)), Decimal(str(volume))
    except Exception:
        return 'block', 'Lượng thuốc hoặc thể tích không hợp lệ.'
    if not a.is_finite() or not v.is_finite() or a <= 0 or v <= 0:
        return 'block', 'Lượng thuốc và thể tích cuối phải là số dương.'
    c = a / v
    if drug_name == 'Nicardipine':
        if c > Decimal('0.2'):
            return 'block', f'Nồng độ {c} mg/mL vượt 0,2 mg/mL của các dạng tham chiếu. Không dùng kết quả này để cài bơm; cần pha lại theo nhãn và quy trình khoa Dược.'
        if nic_mode is None or nic_mode == NIC_MODES[3]:
            return 'review', 'Chưa xác minh dạng chế phẩm. Không thể xác nhận nồng độ chỉ từ tên hoạt chất.'
        target = Decimal('0.2') if nic_mode == NIC_MODES[2] else Decimal('0.1')
        if c != target:
            return 'block', f'Dạng chế phẩm đã chọn yêu cầu {target} mg/mL theo nhãn tham chiếu; hiện là {c} mg/mL.'
        return 'ok', 'Khớp nồng độ nhãn tham chiếu đã chọn. Vẫn phải đối chiếu nhãn đúng sản phẩm, dung môi và quy trình bệnh viện.'
    if drug_name == 'Clevidipine':
        return ('ok', 'Khớp nồng độ chế phẩm 0,5 mg/mL; không được pha loãng.') if c == Decimal('0.5') else ('block', 'Clevidipine chỉ được dùng nguyên dạng 0,5 mg/mL, không pha loãng.')
    return 'review', 'Chưa có quy trình pha được thẩm định cho chế phẩm này; chỉ hỗ trợ tính toán sau khi kiểm tra nhãn và quy trình địa phương.'
