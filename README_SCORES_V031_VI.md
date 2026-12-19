# ER Clinical Copilot v0.3.1 – NIHSS và CHA₂DS₂-VA

## Nâng cấp

- NIHSS: toàn bộ 15 mục (11 nhóm tiêu chí); mỗi mức điểm có giải thích dấu hiệu và hướng dẫn khám ngắn bằng tiếng Việt. Không mặc định chưa khám là 0. Có UN tại các mục NIHSS được phép; UN không được cộng 0 và app không xuất tổng khi còn UN.
- CHA₂DS₂-VA được đặt làm công cụ chính trong Tim mạch theo ESC 2024 và vẫn được sử dụng trong ESC Heart Failure 2026. Bỏ cộng điểm giới nữ. Ngưỡng tham khảo ESC: 0 = thấp theo thang; 1 = cân nhắc chống đông; >=2 = khuyến nghị chống đông ở bệnh nhân đủ điều kiện, sau đánh giá toàn diện. Không tự kê đơn.
- CHA₂DS₂-VASc được giữ trong mục đối chiếu mở rộng vì ACC/AHA 2023 vẫn sử dụng hệ này; **không** áp ngưỡng ESC VA sang VASc.

## Cập nhật từ v0.3

Chỉ thay `ui/scores_panel_v03.py`, thêm `modules/nihss_guidance.py`; có thể bổ sung `tests/test_nihss_v031.py` và README này. Không thay `app.py`, module khí máu hoặc vận mạch, không cần sửa requirements.

## Nguồn y khoa

- NINDS NIH Stroke Scale: https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale
- NIHSS Quick reference: https://www.stroke.org/-/media/stroke-files/fast-resources/fast-bag-tag-ucm_462980.pdf
- ESC AF 2024: https://academic.oup.com/eurheartj/article/45/36/3314/7738779
- ESC HF 2026: https://academic.oup.com/eurheartj/article/47/38/5346/8766302
- ACC/AHA AF 2023: https://www.jacc.org/guidelines/doi/10.1016/j.jacc.2023.08.017

Đây là công cụ hỗ trợ học/chấm điểm, không thay thế khám thần kinh theo biểu mẫu và huấn luyện NIHSS chuẩn, hoặc quyết định kháng đông theo phác đồ cơ sở.
