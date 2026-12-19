# ER Clinical Copilot — ABG v0.2

## Thay đổi
- Giữ nguyên các thẻ trang chủ, GCS/NEWS2/qSOFA/CURB-65 và bộ quy đổi vận mạch.
- pH/PaCO2/HCO3 dùng ô nhập văn bản, chấp nhận `7,497` hoặc `7.497`, không làm tròn khi nhập.
- Phân tích nguyên phát/đồng thời, so bù trừ theo từng giả thuyết; kiềm hô hấp cấp/mạn đều hiện khi thích hợp.
- AG không K, hiệu chỉnh albumin, kiểm tra nhất quán Henderson–Hasselbalch và cảnh báo K/Na/lactate (nếu nhập).
- KHÔNG tự khẳng định chẩn đoán hay điều trị từ một kết quả khí máu.

## Cài PATCH ONLY
1. Giải nén vào gốc repository ER-Clinical-Copilot.
2. Thay `app.py`, thêm `modules/abg_advanced.py` và `tests/test_abg_advanced.py`.
3. Không thay `modules/calculators.py` và requirements.txt hiện tại.
4. Deploy/reboot app Streamlit. Không cần Gemini key.

## Ca nghiệm thu
Nhập pH `7,497`, PaCO₂ `34,8`, HCO₃ `26,3`, Na `150,8`, Cl `111`, K `2,88`, lactate `1,43`.
Kết quả mong đợi:
- Kiềm máu. Nghi phối hợp kiềm hô hấp + kiềm chuyển hóa.
- Giả định kiềm chuyển hóa: PaCO₂ kỳ vọng 41,61 ±5 mmHg, đo 34,8 thấp hơn.
- Giả định kiềm hô hấp cấp: HCO₃ kỳ vọng 22,96 ±2 mmol/L, đo 26,3 cao hơn.
- AG 13,5 mmol/L, cần albumin và tham chiếu labo; không tự suy ra toan AG cao.
- Cảnh báo K 2,88 và Na 150,8 cần đánh giá lâm sàng.

## Nguồn công thức tham khảo
- ATS: https://site.thoracic.org/assemblies/cc/clinical-education/interpretation-of-abgs
- UCSF Hospital Handbook: https://hospitalhandbook.ucsf.edu/01-algorithm-acid-base-disorders/01-algorithm-acid-base-disorders
- MSD Manual: https://www.msdmanuals.com/professional/nephrology/acid-base-regulation-and-disorders/acid-base-regulation

## Giới hạn và sử dụng an toàn
Các công thức bù trừ chỉ ước lượng, có khác biệt nhỏ giữa nguồn; đặc biệt các công thức bù trừ hô hấp cấp/mạn cần bệnh sử. HCO₃ trên máy khí máu thường suy từ pH và PaCO₂, nên phép kiểm tra HH không phải phép đo độc lập. Không dùng làm cơ sở duy nhất để quyết định điều trị. Chỉ dành cho khí máu động mạch người lớn, nghiên cứu/đào tạo; cần bác sĩ và quy trình cơ sở thẩm định trước dùng lâm sàng.
