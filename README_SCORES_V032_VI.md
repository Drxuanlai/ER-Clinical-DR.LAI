# ER Clinical Copilot - v0.3.2: Gợi ý sau khi chấm điểm

## Thay đổi
- Sau kết quả của tất cả 14 công cụ có thêm Ý nghĩa, Cần đánh giá tiếp, Giới hạn áp dụng, Nguồn (nếu có).
- Giữ nguyên giao diện trang chủ 6 ô và ba module hoạt động.
- Gợi ý theo quy tắc cố định, KHÔNG gọi AI, không kê đơn hay quyết định cho về/nhập viện tự động.
- NIHSS/SOFA chưa đầy đủ: không hiện điểm hoặc gợi ý dựa trên tổng điểm chưa có.
- PERC bắt buộc xác nhận xác suất trước xét nghiệm thấp trước khi diễn giải PERC âm tính.
- CHA2DS2-VA áp dụng ngưỡng ESC 2024, phân biệt rõ với VASc Hoa Kỳ.
- Glasgow-Blatchford: chỉ diễn giải GBS 0-1 là nguy cơ rất thấp và xem xét điều kiện khác.
- HEART: phân nhóm thường dùng nhưng không dùng đơn độc loại trừ ACS; ECG và hs-troponin theo phác đồ.

## Cập nhật PATCH lên GitHub (từ v0.3.1)
Thay `app.py`, `ui/scores_panel_v03.py`. Thêm `modules/score_recommendations.py`, `tests/test_score_recommendations_v032.py`.
Không đổi các module Khí máu và Vận mạch, không cần đổi requirements.txt.

## Nguồn chính
- ESC AF 2024: https://academic.oup.com/eurheartj/article/45/36/3314/7738779
- ACC/AHA ACS 2025: https://www.jacc.org/doi/10.1016/j.jacc.2024.11.009
- ESGE NVUGIH 2021: https://www.esge.com/endoscopic-diagnosis-and-management-of-nonvariceal-upper-gastrointestinal-hemorrhage-esge-update-2021
- SSC 2026: https://survivingsepsis.org/guidelines-and-resources/surviving-sepsis-campaign-adult-guidelines
- NINDS NIHSS: https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale

Các lời gợi ý là hỗ trợ bác sĩ đánh giá bước tiếp; trước khi ứng dụng lâm sàng cần được thẩm định và phù hợp phác đồ bệnh viện.
