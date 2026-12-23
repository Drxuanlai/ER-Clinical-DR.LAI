"""Standalone page, or import render_btd in an existing ER Clinical Copilot app."""
import streamlit as st
from btd_calculator import DRUGS, calculate


def render_btd():
    st.header("💉 Bơm tiêm điện | Infusion calculator")
    st.caption("Chuyển đổi liều ↔ mL/giờ. Công cụ tính toán, không tự lựa chọn liều điều trị.")
    st.warning("CHƯA dùng như công cụ kê đơn độc lập. Phải kiểm tra thuốc, dạng muối, chế phẩm, cân nặng, nồng độ thực, đường truyền và quy trình bệnh viện; đối chiếu kết quả độc lập.")

    group = st.selectbox("Nhóm thuốc", ["Tất cả", "Vận mạch", "Inotrope", "Hạ áp / giãn mạch"])
    def in_group(d):
        if group == "Tất cả": return True
        if group == "Vận mạch": return "Vận mạch" in d.group
        if group == "Inotrope": return "inotrope" in d.group.lower()
        return d.group in ("Hạ áp", "Giãn mạch")
    drug_name = st.selectbox("Thuốc", [name for name, d in DRUGS.items() if in_group(d)])
    drug = DRUGS[drug_name]
    direction = st.radio("Chiều chuyển đổi", ["Từ liều → mL/giờ", "Từ mL/giờ → liều"], horizontal=True)
    st.info(f"Đơn vị liều: **{drug.unit}**. Nhập **tổng lượng hoạt chất** và **thể tích dung dịch cuối cùng**, không phải lượng dung môi thêm vào.")
    if drug.note:
        st.info(drug.note)

    if drug_name == "Clevidipine":
        st.caption("Chế phẩm nguyên dạng: 0,5 mg/mL; không tự pha hoặc pha loãng.")
        amount = 25.0
        volume = 50.0
        st.text("Nồng độ cố định: 25 mg/50 mL (0,5 mg/mL)")
    else:
        c1,c2 = st.columns(2)
        with c1:
            amount = st.number_input(f"Tổng lượng thuốc ({drug.concentration_unit})", min_value=0.0, value=0.0, step=1.0, format="%.4f", key=f"amount_{drug_name}")
        with c2:
            volume = st.number_input("Thể tích CUỐI (mL)", min_value=0.0, value=0.0, step=1.0, format="%.2f", key=f"volume_{drug_name}")
    weight = 1.0
    if drug.unit == "mcg/kg/phút":
        weight = st.number_input("Cân nặng dùng tính liều (kg)", min_value=0.0, value=0.0, step=1.0, format="%.2f")
    label = f"Liều chỉ định ({drug.unit})" if direction.startswith("Từ liều") else "Tốc độ đang truyền (mL/giờ)"
    entered = st.number_input(label, min_value=0.0, value=0.0, step=0.1, format="%.5f")
    confirmed = st.checkbox("Tôi đã đối chiếu đơn vị, tổng lượng thuốc, thể tích cuối và chế phẩm thực tế", value=False)
    if st.button("Tính toán", type="primary", disabled=not confirmed):
        try:
            mode = "dose_to_rate" if direction.startswith("Từ liều") else "rate_to_dose"
            r = calculate(drug_name, amount, volume, weight, entered, mode)
            st.metric("Kết quả tính (chưa làm tròn trong lõi)", f"{r['result']:.6f} {r['result_unit']}")
            st.write(f"Nồng độ: **{r['concentration']:.6f} {drug.concentration_unit}/mL**")
            if r["result"] > 100 and mode == "dose_to_rate":
                st.warning("Tốc độ >100 mL/giờ: kiểm tra lại thể tích, nồng độ và khả năng sử dụng bơm trước khi áp dụng.")
            st.caption("Phải kiểm tra chéo kết quả và chọn mức làm tròn phù hợp với thiết bị. Không tự suy ra liều khuyến nghị từ phép đổi đơn vị.")
        except ValueError as exc:
            st.error(str(exc))

if __name__ == "__main__":
    st.set_page_config(page_title="ER Copilot | BTĐ", layout="centered")
    render_btd()
