"""Read-only early Phase 2 preview: no automatic drug dose or correction plans."""
import streamlit as st
from phase2_calculators import calculated_osmolality, anion_gap, cockcroft_gault


def render_phase2():
    st.subheader('⚗️ Phase 2 · Điện giải và chức năng thận (beta)')
    st.warning('Bản thử nghiệm công thức, không đưa ra chỉ định bù dịch, điều chỉnh natri/kali hoặc liều thuốc. Đối chiếu lâm sàng và xét nghiệm.')
    tab1, tab2, tab3 = st.tabs(['Osmolality & AG', 'CrCl (Cockcroft–Gault)', 'Emergency Drugs'])
    with tab1:
        st.caption('Tất cả Na, glucose, ure, Cl, HCO₃⁻: mmol/L; albumin: g/dL.')
        a, b = st.columns(2)
        with a:
            na = st.number_input('Na⁺ (mmol/L)', 0.0, 220.0, 140.0, key='p2_na')
            gluc = st.number_input('Glucose (mmol/L)', 0.0, 100.0, 5.5, key='p2_glu')
            urea = st.number_input('Ure (mmol/L)', 0.0, 100.0, 5.0, key='p2_urea')
        with b:
            cl = st.number_input('Cl⁻ (mmol/L)', 0.0, 180.0, 104.0, key='p2_cl')
            hc = st.number_input('HCO₃⁻ (mmol/L)', 0.0, 65.0, 24.0, key='p2_hco3')
            with_alb = st.checkbox('Hiệu chỉnh AG theo albumin', key='p2_albumin_check')
            alb = st.number_input('Albumin (g/dL)', 0.1, 8.0, 4.0, key='p2_alb') if with_alb else None
        if st.button('Tính osmolality và AG', key='p2_calc_lytes'):
            try:
                st.metric('Osmolality tính toán', f'{calculated_osmolality(na,gluc,urea):.1f} mOsm/kg')
                ag, corr = anion_gap(na,cl,hc,alb)
                st.write(f'AG (không K⁺): **{ag:.1f} mmol/L**')
                if corr is not None: st.write(f'AG hiệu chỉnh albumin: **{corr:.1f} mmol/L**')
                st.caption('Đây là osmolality tính toán, không phải measured osmolality; không đánh giá osmolar gap khi chưa có kết quả đo thực tế.')
            except ValueError as exc: st.error(str(exc))
    with tab2:
        age = st.number_input('Tuổi (năm)', 18, 120, 60, key='p2_age')
        weight = st.number_input('Cân nặng dùng trong công thức (kg)', 1.0, 350.0, 60.0, key='p2_w')
        scr = st.number_input('Creatinine huyết thanh (mg/dL)', 0.01, 30.0, 1.0, key='p2_scr')
        female = st.checkbox('Nữ (hệ số 0,85 theo công thức)', key='p2_female')
        st.caption('Chỉ nhập creatinine theo mg/dL; nếu labo dùng µmol/L phải quy đổi trước. Lựa chọn cân nặng phù hợp thể trạng là vấn đề lâm sàng, không tự động suy ra từ đây.')
        if st.button('Tính CrCl ước tính', key='p2_crcl'):
            st.metric('CrCl Cockcroft–Gault', f'{cockcroft_gault(age,weight,scr,female):.1f} mL/phút')
            st.warning('Không tin cậy khi creatinine chưa ổn định/AKI; không thay thế đánh giá thận trước chỉnh liều thuốc.')
    with tab3:
        st.info('Đã dựng vị trí module Emergency Drugs. Chưa mở tính liều: mỗi thuốc cần xác minh nguồn, chỉ định, liều, đơn vị, chống chỉ định và quy trình địa phương trước khi kích hoạt.')
