# ER Clinical Copilot v0.3.4 - Score Safety Audit

## Loi da sua

1. GCS 15/15: ghi **dap ung day du theo E4 V5 M6**, khong con "giam dap ung nhe". GCS 13-14 ghi "duoi muc toi da"; 9-12 giam dap ung dang ke; 3-8 giam dap ung nang. Phan loai do nang chan thuong so nao chi ap dung trong dung benh canh. GCS 15 khong loai tru chan thuong nao/benh ly than kinh.
2. NIHSS 0: khong tu goi la "thieu hut nhe"; phan biet NIHSS 0 voi 1-4. NIHSS 0 khong loai tru dot quy.
3. Kiem tra khoang diem hop le truoc dien giai cho GCS, NIHSS, NEWS2, CURB-65, qSOFA, HEART, Wells PE, GBS, SOFA, CHA2DS2-VA, HAS-BLED; tu choi diem am, vuot thang, khong phai so hoac NaN.
4. PERC: cac yeu to benh su co trang thai Chua danh gia / Khong / Co. Khong the hien "PERC am tinh" neu chua xac nhan du 8 tieu chi VA nguy co truoc xet nghiem thap.
5. GCS khong mac dinh E4 V5 M6 truoc khi kham; qSOFA, NEWS2, CURB-65 khong am tham coi y thuc/lua chon oxy la binh thuong neu chua nhap.
6. Wells PE, GBS, CHA2DS2-VA, HAS-BLED: bat buoc tick xac nhan da khai thac du cac yeu to; cac checkbox bo trong duoc hieu la "Khong" CHI SAU XAC NHAN.
7. Sua loi hien thi qSOFA: gia tri 'Khong' khong bi ghi la 'Thay doi y thuc' trong danh sach thanh phan.

## File thay doi

- `app.py`: giao dien thang diem goc.
- `ui/scores_panel_v03.py`: bo sung gate khai thac thong tin.
- `modules/score_actionable_v033.py`: sua nguong diem va dien giai.
- `tests/test_score_actionable_v033.py`: cap nhat ca kiem thu cu sai (GCS=2 khong hop le).
- `tests/test_score_boundaries_v034.py`: bo test moi.

## Cach cap nhat

- Neu repo da co v0.3.3 day du: giai nen PATCH ONLY va upload 5 file thay doi vao duong dan tuong ung, khong tao thu muc trung gian.
- Neu repo thieu module phu thuoc hoac tung gap ModuleNotFoundError: su dung FULL v0.3.4, upload noi dung ZIP vao thu muc goc repository (luu tru ban sao truoc khi thay).
- Main file Streamlit `app.py`, khong can thay `requirements.txt`, khong can API key.

## Gioi han

- Kiem thu cong thuc va logic bang pytest, khong thay the tham dinh lam sang.
- Chua kiem thu giao dien click tren Streamlit Cloud trong moi truong nay.
- GBS, HEART, NIHSS, SOFA... la cong cu ho tro, khong the tu dong quyet dinh chan doan, cho ve, nhap vien hay dieu tri.
- Gia tri nam ngoai thang diem bi tu choi o tang dien giai, nhung moi cong thuc can duoc doi chieu guideline chuan tai co so truoc khi su dung cho benh nhan.

Nguon:
- Glasgow Coma Scale official FAQ: https://www.glasgowcomascale.org/faq/
- NICE NG250, CURB-65: https://www.nice.org.uk/guidance/ng250/chapter/recommendations
- RCP NEWS2: https://www.rcp.ac.uk/improving-care/resources/national-early-warning-score-news-2/
- NINDS NIHSS: https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale
