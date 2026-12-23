"""ER Clinical Copilot - BTĐ v0.2 Streamlit UI; no prescriptions or patient data storage."""
import streamlit as st
from btd_calculator import DRUGS, calculate, dose_table, rate_table, parse_levels, formula_text


def _fmt(value, digits=6):
    return f'{value:,.{digits}f}'.rstrip('0').rstrip('.') if value != 0 else '0'


def render_btd():
    st.subheader('💧 BTĐ v0.2 · Thuốc truyền tĩnh mạch')
    st.caption('Chuyển đổi đơn vị theo y lệnh đã có; không đưa ra liều khởi đầu, liều mục tiêu hoặc hướng dẫn pha chuẩn.')
    st.warning('CÔNG CỤ NGHIÊN CỨU. Không dùng kết quả làm y lệnh hoặc cài bơm khi chưa có quy trình kiểm định tại đơn vị và kiểm tra độc lập.')
    group = st.selectbox('Nhóm thuốc', ['Tất cả', 'Vận mạch', 'Inotrope', 'Hạ áp / giãn mạch'], key='btd_group')

    def included(item):
        if group == 'Tất cả':
            return True
        if group == 'Vận mạch':
            return 'Vận mạch' in item.group
        if group == 'Inotrope':
            return 'inotrope' in item.group.lower() or 'Inotrope' in item.group
        return item.group in ('Hạ áp', 'Giãn mạch')

    names = [name for name, obj in DRUGS.items() if included(obj)]
    name = st.selectbox('Thuốc', names, key='btd_drug')
    drug = DRUGS[name]
    st.info(f'Đơn vị liều: **{drug.unit}**. Lượng thuốc phải là **hoạt chất thực tế**, thể tích là **thể tích cuối**, không phải lượng dung môi thêm vào.')
    if drug.note:
        st.caption(drug.note)

    if name == 'Clevidipine':
        amount, volume = 25.0, 50.0
        st.info('Clevidipine: nhũ tương 0,5 mg/mL dùng nguyên dạng, không pha loãng. Ví dụ quy đổi 25 mg/50 mL; phải đối chiếu nhãn chế phẩm đang có.')
    else:
        left, right = st.columns(2)
        with left:
            amount = st.number_input(f'Tổng lượng hoạt chất ({drug.concentration_unit})', min_value=0.0, value=0.0, step=0.1, format='%.4f', key=f'btd_amt_{name}')
        with right:
            volume = st.number_input('Thể tích CUỐI (mL)', min_value=0.0, value=0.0, step=1.0, format='%.2f', key=f'btd_vol_{name}')

    weight = 1.0
    if drug.unit == 'mcg/kg/phút':
        weight = st.number_input('Cân nặng sử dụng để tính liều (kg)', min_value=0.0, value=0.0, step=0.5, format='%.2f', key='btd_weight')

    direction = st.radio('Chế độ', ['Liều → mL/giờ', 'mL/giờ → liều'], horizontal=True, key='btd_direction')
    mode = 'dose_to_rate' if direction.startswith('Liều') else 'rate_to_dose'
    value_label = f'Liều có y lệnh ({drug.unit})' if mode == 'dose_to_rate' else 'Tốc độ cần kiểm tra (mL/giờ)'
    entered = st.number_input(value_label, min_value=0.0, value=0.0, step=0.1, format='%.5f', key=f'btd_value_{mode}_{name}')
    confirmed = st.checkbox('Tôi đã đối chiếu tên thuốc, đơn vị, hàm lượng, dạng hoạt chất, thể tích cuối và y lệnh thực tế.', key='btd_verified')
    if st.button('Tính / kiểm tra', type='primary', disabled=not confirmed, key='btd_compute'):
        try:
            r = calculate(name, amount, volume, weight, entered, mode)
            st.metric('Kết quả (lõi không làm tròn)', f"{_fmt(r['result'])} {r['result_unit']}")
            st.write(f"Nồng độ tính: **{_fmt(r['concentration'])} {drug.concentration_unit}/mL**")
            st.code(formula_text(name), language=None)
            st.caption('Kết quả hiển thị có làm tròn; số tính toán giữ độ chính xác Decimal. Kiểm tra khả năng cài đặt và bước tăng của bơm; không sao chép số hiển thị thành y lệnh tự động.')
            if mode == 'dose_to_rate' and r['result'] > 100:
                st.warning('Tốc độ >100 mL/giờ: cần kiểm tra lại nồng độ, lượng thuốc, khả năng thiết bị và y lệnh.')
        except ValueError as error:
            st.error(str(error))

    st.divider()
    with st.expander('📊 Bảng quy đổi nhiều mức liều / tốc độ do người dùng nhập', expanded=False):
        st.caption('Tự nhập các mức có trong y lệnh hoặc quy trình đơn vị. Không tự sinh dải liều khuyến cáo. Cách nhau bằng dấu chấm phẩy (;), số thập phân dùng dấu chấm (.).')
        values = st.text_area('Các mức cần quy đổi', placeholder='0.05; 0.1; 0.15', key=f'btd_levels_{mode}_{name}', height=75)
        if st.button('Tạo bảng quy đổi', key='btd_make_table'):
            if not confirmed:
                st.error('Cần xác nhận kiểm tra dữ liệu trước khi lập bảng.')
            else:
                try:
                    levels = parse_levels(values)
                    if mode == 'dose_to_rate':
                        rows = dose_table(name, amount, volume, weight, levels)
                        data = [{f'Liều ({drug.unit})': _fmt(row['dose']), 'Tốc độ (mL/giờ)': _fmt(row['rate_ml_h'])} for row in rows]
                    else:
                        rows = rate_table(name, amount, volume, weight, levels)
                        data = [{'Tốc độ (mL/giờ)': _fmt(row['rate_ml_h']), f'Liều ({drug.unit})': _fmt(row['dose'])} for row in rows]
                    st.dataframe(data, use_container_width=True, hide_index=True)
                    st.caption('Giá trị được làm tròn để hiển thị. Chưa kiểm định để dùng như bảng chuẩn dán tại bơm.')
                except ValueError as error:
                    st.error(str(error))

    with st.expander('🔎 Kiểm tra trước khi dùng ở môi trường lâm sàng'):
        st.markdown('''
- Kiểm tra đúng bệnh nhân, thuốc, hoạt chất (base/salt), đơn vị, đường truyền, y lệnh.
- Đọc nhãn và xác nhận **tổng thể tích cuối**, không cộng nhầm thể tích pha.
- Kiểm tra cân nặng áp dụng cho thuốc theo kg; không áp cân nặng cho thuốc tính mg/giờ hay đơn vị/phút.
- Đối chiếu giới hạn bơm, quy trình khoa, tốc độ thay đổi liều, tương hợp và đường truyền.
- Kiểm tra chéo độc lập với nhân viên có thẩm quyền. Công cụ **không** kiểm soát bơm truyền.
''')


if __name__ == '__main__':
    st.set_page_config(page_title='ER Copilot | BTĐ v0.2', layout='centered')
    render_btd()
