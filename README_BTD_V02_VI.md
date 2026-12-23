# ER Clinical Copilot — BTĐ v0.2

## Tệp cập nhật

- `app.py`: bản đầy đủ theo nhánh `main` công khai tại thời điểm 23/12/2026; chỉ đổi nhãn ô vận mạch và nối hàm `pressors()` sang `render_btd()`.
- `btd_calculator.py`: lõi Decimal; 9 thuốc; tính xuôi, tính ngược; bảng nhiều mức.
- `btd_streamlit.py`: giao diện nhập nồng độ thực, cân nặng, chiều tính, xác nhận dữ liệu, bảng quy đổi.
- `test_btd.py`: 27 kiểm thử tự động.

## Cách cập nhật GitHub

1. Mở https://github.com/Drxuanlai/ER-Clinical-DR.LAI ở nhánh **main**.
2. Dùng **Add file → Upload files**, kéo thả bốn tệp `.py` trên vào **thư mục gốc** (cùng cấp với `requirements.txt`). Chọn ghi đè các file cũ cùng tên.
3. Commit cả bốn tệp trong **cùng một commit**. Không chạm vào thư mục `modules/`, `ui/`, `tests/`.
4. Streamlit sẽ triển khai lại app. Chọn **BTĐ · Thuốc truyền** từ trang chủ.
5. Nếu nhánh main đã được sửa sau lúc tạo gói, đối chiếu diff `app.py` trước khi ghi đè.

## Kiểm thử trước khi sử dụng

```
python -m pip install -r requirements.txt
python -m pytest -q test_btd.py
streamlit run app.py
```

Ví dụ đối chiếu số học: noradrenaline 4 mg/50 mL, 60 kg, 0.1 mcg/kg/phút → 4.5 mL/giờ; nicardipine 25 mg/50 mL, 5 mg/giờ → 10 mL/giờ; vasopressin 20 đơn vị/50 mL, 0.03 đơn vị/phút → 4.5 mL/giờ.

## Giới hạn an toàn

Đây là **công cụ quy đổi toán học thử nghiệm**, chưa được thẩm định như phần mềm y tế. Không tự chọn liều, không tự động kê đơn, không điều khiển bơm, không lưu dữ liệu người bệnh. Mọi lượng thuốc/ thể tích do người dùng tự nhập (trừ nồng độ nhũ tương clevidipine 0.5 mg/mL), và không có nồng độ pha nào được coi là chuẩn của mọi bệnh viện.

Chú ý: nhãn clevidipine yêu cầu dùng nguyên dạng, không pha loãng. Phải xác minh hoạt chất và đơn vị thực tế, quy trình pha, giới hạn bơm và kiểm tra chéo bởi nhân viên có thẩm quyền trước khi áp dụng lâm sàng.
