# ER Clinical Copilot v0.3 — Scores & Calculators

## Deploy nhanh

- Nếu đang dùng **v0.2**, cập nhật các file trong `ER_Clinical_Copilot_SCORES_v0_3_PATCH_ONLY.zip` vào repo cùng đường dẫn (ghi đè `app.py`).
- Nếu bắt đầu từ đầu, giải nén ZIP FULL và upload **các file bên trong** lên gốc repo.
- Giữ `requirements.txt`, Streamlit Cloud entrypoint `app.py`, không cần Gemini API.
- Kiểm tra `python -m unittest discover -s tests -v` trước khi deploy.

## Nội dung

Trang chủ giữ 6 ô. Thang điểm có tìm kiếm theo bệnh cảnh và yêu thích (yêu thích lưu tạm trong phiên trình duyệt).

- Công cụ sẵn có: GCS, qSOFA, NEWS2, CURB-65.
- Bổ sung: HEART, Wells PE, PERC, NIHSS (15 mục), SOFA (6 thành phần đã chấm), Glasgow–Blatchford, CHA₂DS₂-VASc (kèm CHA₂DS₂-VA), HAS-BLED, CrCl Cockcroft–Gault, calculated/effective osmolality.

## Lưu ý lâm sàng và giới hạn

- **HEART**: trường History và ECG cần bác sĩ đánh giá; mức troponin phụ thuộc ULN của đúng xét nghiệm. Không dùng điểm để tự loại trừ ACS.
- **PERC**: chỉ diễn giải khi bác sĩ đánh giá xác suất PE trước xét nghiệm là thấp; PERC âm tính không dùng cho quần thể ngoài điều kiện áp dụng.
- **NIHSS**: cần khám theo phương pháp chuẩn; nếu không thực hiện được một mục, chương trình không tự tính là 0. Cần đối chiếu nguyên bản NIHSS về tình huống `UN`.
- **SOFA**: giai đoạn này nhập thủ công *điểm 0–4 của sáu hệ cơ quan*, không suy điểm tự động từ dữ liệu chưa đủ. Cần thang chuẩn để chấm từng cơ quan (đặc biệt điều kiện P/F, vận mạch và lượng nước tiểu).
- **GBS**: nhập **urê mmol/L**, không phải BUN mg/dL; Hb dùng g/dL.
- **HAS-BLED**: không tự coi nguy cơ xuất huyết cao là chống chỉ định chống đông.
- **CHA₂DS₂-VA**: ESC 2024 dùng phiên bản không tính giới tính nữ; công cụ hiển thị cả hai cho mục đích đối chiếu.
- **CrCl**: cần xác nhận loại cân nặng dùng trong Cockcroft–Gault; giới hạn đáng kể khi AKI hoặc creatinin thay đổi nhanh.
- **Osmolality**: công thức ước tính, không thay thế osmolality đo; không tự suy osmolar gap.

## Tham khảo kiểm chứng tiêu chuẩn

- NINDS, NIH Stroke Scale: https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale
- Royal College of Physicians, NEWS2: https://www.rcplondon.ac.uk/resources/national-early-warning-score-news-2/
- AHA/ACC 2026 PE guideline: https://www.jacc.org/doi/10.1016/j.jacc.2025.11.005
- NHS, Glasgow-Blatchford: https://handbook.ggcmedicines.org.uk/guidelines/gastrointestinal-system/glasgow-blatchford-score/
- ESC 2024 AF: https://academic.oup.com/eurheartj/article/45/36/3314/7738779

**Trạng thái:** nghiên cứu / chạy thử. Công thức đã được kiểm tra bằng unit tests, chưa được kiểm định như thiết bị/phần mềm quyết định lâm sàng và chưa được thử Streamlit Cloud trong môi trường này. Đối chiếu phác đồ bệnh viện và phiên bản hướng dẫn được phê duyệt.
