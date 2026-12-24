# ER Clinical – Phase 1 stable / Phase 2 beta, 24-12-2026

## Phạm vi
- Phase 1: giữ nguyên `app.py` gốc từ gói BTĐ v0.2 (đã lưu trước đó), giữ nguyên lời gọi `ui.scores_panel_v03`, `modules.calculators`, `modules.abg_advanced`; **không bao gồm** các file thư viện này vì chúng đã nằm trong repo.
- BTĐ v0.3: kiểm tra nồng độ theo **dạng nicardipine**, cảnh báo/chặn tình huống 20 mg/50 mL = 0,4 mg/mL; ghi rõ 0,1 mg/mL cho dạng lọ đậm đặc theo nhãn tham chiếu, 0,1/0,2 mg/mL cho dạng túi pha sẵn. Các chế phẩm khác phải đối chiếu nhãn cụ thể.
- Hiển thị liều khởi đầu theo nhãn cho những thuốc/bệnh cảnh xác minh được; tuyệt đối không tự nạp vào trường y lệnh. Các thuốc còn lại hiển thị chưa xác minh.
- Phase 2 beta: công thức osmolality (mmol/L), anion gap và albumin, CrCl Cockcroft–Gault. Emergency Drugs mới là chỗ trống, **chưa kích hoạt** tính liều thuốc cấp cứu.
- Bỏ ô ECG. Bỏ Airway/RSI.

## Các file cần upload cùng lúc vào ROOT GitHub
`app.py`, `btd_calculator.py`, `btd_streamlit.py`, `btd_safety.py`, `phase2_calculators.py`, `phase2_streamlit.py`, `test_btd.py`, `test_phase1_phase2.py`.

## Kiểm thử
`python -m unittest discover -p 'test*.py' -v`
Chưa kiểm thử giao diện trực tiếp trên Streamlit Cloud. Chưa thẩm định sử dụng trên người bệnh.

## Đặc biệt quan trọng
Trạng thái "khớp nồng độ" **không đồng nghĩa được phép pha thuốc**: nhãn chế phẩm, đường truyền, tương hợp, độ ổn định và quy trình bệnh viện phải kiểm tra riêng. Không được xem 0,2 mg/mL là nồng độ pha chuẩn cho lọ đậm đặc bất kỳ.

## Tài liệu tra cứu
- Nicardipine lọ: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=b0e2bed3-f928-43ab-a05c-275bedc9856f
- Nicardipine dạng pha sẵn: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f12cea0d-b7cd-41d8-b551-2c74cc7f5f4e
- Clevidipine: https://dailymed.nlm.nih.gov/dailymed/drugInfo.cfm?setid=f9290625-b723-4eda-bab8-a97bef6041f6
- Các thuốc khác có link theo từng mục ngay trên giao diện BTĐ.
