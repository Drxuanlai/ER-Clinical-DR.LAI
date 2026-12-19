# ER Clinical Copilot v0.3.3 – Actionable Score Interpretation

Bản cập nhật trên v0.3.2, giữ sáu ô trang chủ và các module Khí máu/Vận mạch.

## Điểm mới

- Diễn giải theo ngưỡng **14 công cụ** đang có; mỗi kết quả gồm: phân tầng, ý nghĩa, yếu tố đóng góp điểm (khi có dữ liệu), đánh giá tiếp, cảnh báo nguy hiểm độc lập với điểm, giới hạn và đường dẫn nguồn.
- GCS: diễn giải điểm và thành phần E/V/M; phân loại 9–12 chỉ theo bối cảnh chấn thương sọ não; không dùng số GCS đơn độc quyết định đường thở.
- CURB-65: mức nguy cơ 0–1, 2, 3–5 theo NICE NG250; chú ý các thành phần cộng điểm (ví dụ HATTr ≤60).
- NIHSS: phân nhóm mức độ thường dùng; nhấn mạnh thời điểm last-known-well, kiểm tra glucose, kích hoạt stroke pathway, không suy chỉ định tái tưới máu từ điểm.
- NEWS2: phân biệt tổng điểm ≥5/≥7 và điểm 3 ở một thông số.
- HEART, Wells PE, PERC, GBS, CHA₂DS₂-VA, HAS-BLED, SOFA, CrCl và Osmolality: gợi ý theo ngưỡng/điều kiện áp dụng, không tự đưa y lệnh.
- Sửa nhãn `Wells PE (3 mức / 2 mức)` không khớp key nội bộ khiến trước đây không hiện gợi ý.
- Các giá trị thiếu vẫn phải được đánh giá đúng; NIHSS/SOFA không tự giả định 0.

## Cập nhật GitHub – PATCH ONLY

Tải ZIP patch, giải nén và upload giữ đúng cấu trúc thư mục:

- `app.py` (thay)
- `ui/scores_panel_v03.py` (thay)
- `modules/score_actionable_v033.py` (mới)
- `tests/test_score_actionable_v033.py` (mới)
- `README_SCORES_V033_VI.md` (mới)

**Lưu ý phụ thuộc:** patch này áp dụng trên *v0.3.2 hoàn chỉnh*. Repository phải có `modules/nihss_guidance.py`, `modules/score_recommendations.py`, `modules/scores_extended.py` và các file khác của v0.3.2. Nếu chưa chắc đã upload đầy đủ, dùng ZIP FULL v0.3.3 để tránh `ModuleNotFoundError`.

Main file: `app.py`. Không cần thay `requirements.txt` hoặc API key.

## Nguồn chính được đối chiếu

- NICE NG250: https://www.nice.org.uk/guidance/ng250/chapter/Recommendations
- AHA/ASA Acute Ischemic Stroke Guideline 2026: https://www.ahajournals.org/doi/10.1161/STR.0000000000000513
- ACC/AHA ACS Guideline 2025: https://www.jacc.org/doi/10.1016/j.jacc.2024.11.009
- ESC AF Guideline 2024: https://academic.oup.com/eurheartj/article/45/36/3314/7738779
- RCP NEWS2: https://www.rcp.ac.uk/improving-care/resources/national-early-warning-score-news-2/
- NINDS NIHSS: https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale

## Kiểm tra

Tại repository chạy `python -m pytest -q`.

Nhập các ca minh họa: GCS E2 V3 M4 = 9; CURB-65: tuổi 72, HATTr 60, các mục khác không đạt ngưỡng = 2; NIHSS hoàn thành 15 mục với tổng 9.

Các gợi ý có tính tham khảo và không thay thế thăm khám, phác đồ cơ sở, xác nhận chẩn đoán, đánh giá chống chỉ định hoặc y lệnh. Phần mềm chưa được thẩm định độc lập cho quyết định cấp cứu thực tế.
