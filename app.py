import streamlit as st
from modules.calculators import gcs,qsofa,curb65,news2,abg,infusion_rate,reverse_dose

st.set_page_config(page_title='ER Clinical Copilot', page_icon='🩺', layout='wide', initial_sidebar_state='collapsed')
st.markdown('''<style>
.block-container{max-width:1000px;padding-top:1.3rem;padding-bottom:3rem}
html,body,[class*="css"]{font-family:Arial, sans-serif}
h1{font-weight:750;letter-spacing:-.035em}
div[data-testid="stButton"] button{border-radius:14px;min-height:54px;text-align:left;border:1px solid #d9dce0;background:white;color:#20252b;font-weight:650}
div[data-testid="stButton"] button:hover{border-color:#7c8798;background:#f8fafc}
.er-sub{color:#667085;margin-top:-12px;margin-bottom:18px;font-size:1.03rem}
.er-card{border:1px solid #e3e6ea;border-radius:18px;padding:13px 18px;background:#fff;margin-top:12px}
.er-small{color:#687485;font-size:.85rem}
</style>''',unsafe_allow_html=True)

if 'page' not in st.session_state: st.session_state.page='home'

def field(label, value, step=1.0, min_value=0.,max_value=None,key=None):
    return st.number_input(label,min_value=float(min_value),max_value=float(max_value) if max_value is not None else None,value=float(value),step=float(step),key=key)

def go(name):st.session_state.page=name

def header():
    st.title('ER Clinical Copilot')
    st.markdown('<div class="er-sub">Emergency & Critical Care Toolkit</div>',unsafe_allow_html=True)
    st.caption('Bản MVP nghiên cứu cho người lớn · Không lưu dữ liệu định danh bệnh nhân · Không thay thế đánh giá của bác sĩ')

def home():
    header()
    cards=[('📋  Thang điểm','GCS · qSOFA · NEWS2 · CURB-65','scores',True),('💉  Liều thuốc','Theo cân nặng, chức năng thận và chỉ định','meds',False),('💧  Vận mạch','Quy đổi mcg/kg/phút ↔ mL/giờ','pressors',True),('⚗️  Khí máu','pH · PaCO₂ · HCO₃⁻ · AG · Winter','abg',True),('♡  ECG nhanh','Nhịp · QRS · QTc · ST–T','ecg',False),('📖  Phác đồ cấp cứu','Checklist theo bệnh cảnh','protocols',False)]
    for i in range(0,len(cards),2):
        cols=st.columns(2,gap='medium')
        for col,(name,desc,target,enabled) in zip(cols,cards[i:i+2]):
            with col:
                with st.container(border=True):
                    st.markdown(f'#### {name}')
                    st.caption(desc if enabled else desc+' · Sắp bổ sung')
                    if st.button('Mở module' if enabled else 'Chưa mở',key='card_'+target,disabled=not enabled,use_container_width=True):go(target);st.rerun()

def top(title):
    if st.button('← Trang chủ',key='back'):go('home');st.rerun()
    st.header(title)

def scores():
    top('📋 Thang điểm cấp cứu')
    name=st.selectbox('Chọn thang điểm',['GCS','qSOFA','NEWS2','CURB-65'])
    if name=='GCS':
        a,b,c=st.columns(3)
        with a: e=st.selectbox('Mở mắt (E)',[4,3,2,1],format_func=lambda v:{4:'4 · Tự nhiên',3:'3 · Khi gọi',2:'2 · Khi đau',1:'1 · Không'}[v])
        with b: v=st.selectbox('Lời nói (V)',[5,4,3,2,1],format_func=lambda x:{5:'5 · Định hướng',4:'4 · Lú lẫn',3:'3 · Từ không phù hợp',2:'2 · Âm không hiểu',1:'1 · Không'}[x])
        with c: m=st.selectbox('Vận động (M)',[6,5,4,3,2,1],format_func=lambda x:{6:'6 · Làm theo lệnh',5:'5 · Định vị đau',4:'4 · Rút chi',3:'3 · Gấp bất thường',2:'2 · Duỗi bất thường',1:'1 · Không'}[x])
        st.metric('GCS',f'{gcs(e,v,m)}/15');st.caption(f'E{e} V{v} M{m}. Khi không đánh giá được do NKQ/an thần, không tự chấm V=1; ghi thành phần không kiểm tra được.')
    elif name=='qSOFA':
        a,b=st.columns(2)
        with a: rr=field('Nhịp thở /phút',20,max_value=100)
        with b: sbp=field('Huyết áp tâm thu mmHg',120,max_value=300)
        altered=st.checkbox('Thay đổi ý thức (GCS < 15)')
        score=qsofa(rr,sbp,altered);st.metric('qSOFA',f'{score}/3')
        st.caption('qSOFA không được dùng một mình để loại trừ hoặc sàng lọc nhiễm khuẩn huyết.')
    elif name=='CURB-65':
        c=st.checkbox('Lú lẫn mới xuất hiện')
        a,b,d=st.columns(3)
        with a: u=field('Urê (mmol/L)',5,step=.1,max_value=100)
        with b: rr=field('Nhịp thở /phút',18,max_value=100)
        with d: age=st.number_input('Tuổi',min_value=0,max_value=120,value=60)
        a,b=st.columns(2)
        with a: sbp=field('HATT mmHg',120,max_value=300)
        with b: dbp=field('HATTr mmHg',80,max_value=200)
        st.metric('CURB-65',f'{curb65(c,u,rr,sbp,dbp,age)}/5')
        st.caption('Dùng trong đánh giá viêm phổi mắc phải cộng đồng ở người lớn; không thay thế đánh giá mức độ nặng và chỉ định nhập viện.')
    else:
        a,b,c=st.columns(3)
        with a: rr=field('Nhịp thở /phút',18,max_value=100);spo2=field('SpO₂ (%)',97,max_value=100)
        with b: sbp=field('HATT (mmHg)',120,max_value=300);pulse=field('Mạch /phút',85,max_value=250)
        with c:temp=field('Nhiệt độ °C',37,step=.1,min_value=25,max_value=45)
        oxygen=st.checkbox('Đang thở oxy bổ sung')
        alert=st.checkbox('Tỉnh táo, không có lú lẫn mới (Alert)',value=True)
        scale=st.radio('Thang SpO₂',['Scale 1','Scale 2 (chỉ khi bác sĩ chỉ định, mục tiêu 88–92%)'],horizontal=False)
        score,parts=news2(rr,spo2,oxygen,sbp,pulse,temp,alert,1 if scale.startswith('Scale 1') else 2)
        st.metric('NEWS2',score);st.dataframe([{'Thông số':k,'Điểm':v} for k,v in parts.items()],hide_index=True,use_container_width=True)
        if score>=7:st.warning('NEWS2 ≥7: mức nguy cơ cao theo NEWS2; đánh giá và đáp ứng theo quy trình đơn vị.')
        elif score>=5 or 3 in parts.values():st.info('NEWS2 cần đánh giá đáp ứng lâm sàng; một thông số đạt 3 điểm cũng cần chú ý.')
        st.caption('Scale 2 không áp dụng mặc định cho mọi người bệnh COPD. Tham khảo NEWS2 RCP.')

def abg_view():
    top('⚗️ Phân tích khí máu')
    a,b,c=st.columns(3)
    with a:ph=field('pH',7.4,step=.01,min_value=6.6,max_value=7.9)
    with b:co2=field('PaCO₂ (mmHg)',40,min_value=5,max_value=150)
    with c:hco3=field('HCO₃⁻ (mmol/L)',24,step=.1,min_value=1,max_value=60)
    with st.expander('Điện giải và albumin (để tính AG)',expanded=False):
        include=st.checkbox('Có Na và Cl')
        if include:
            a,b=st.columns(2)
            with a:na=field('Na (mmol/L)',140,min_value=90,max_value=190)
            with b:cl=field('Cl (mmol/L)',104,min_value=50,max_value=150)
        hasalb=st.checkbox('Có albumin (g/dL)',disabled=not include)
        if include and hasalb:alb=field('Albumin g/dL',4,step=.1,min_value=.5,max_value=7)
    try:
        r=abg(ph,co2,hco3,na if include else None,cl if include else None,alb if include and hasalb else None)
        st.subheader(r['ph_state'])
        for x in r['findings']:st.write('• '+x)
        if not r['findings']:st.write('Chưa đủ bằng chứng để phân loại một rối loạn đơn thuần từ ba thông số; xem thêm bối cảnh và xét nghiệm.')
        if 'winter' in r:
            st.metric('PaCO₂ dự kiến theo Winter',f"{r['winter'][0]}–{r['winter'][1]} mmHg")
            st.write(r['winter_interpretation'])
        if 'ag' in r:
            st.metric('Anion gap (không K⁺)',f"{r['ag']} mmol/L")
            if 'ag_corrected' in r:st.write(f"AG hiệu chỉnh albumin: **{r['ag_corrected']} mmol/L**")
            if 'delta_ratio' in r:st.write(f"Delta ratio (tham khảo): **{r['delta_ratio']}**")
        for w in r['warnings']:st.caption('⚠ '+w)
        st.caption('Chỉ có Winter được đánh giá bù trừ tự động trong MVP. Không diễn giải bù trừ hô hấp mạn/kiềm chuyển hóa bằng quy tắc một chiều khi chưa xác định thời gian bệnh.')
    except ValueError as e:st.error(str(e))

def pressors():
    top('💧 Quy đổi tốc độ truyền vận mạch')
    st.warning('CHẾ ĐỘ TÍNH TOÁN / NGHIÊN CỨU. Không phải bảng liều kê đơn hay hướng dẫn pha thuốc. Chỉ dùng khi y lệnh, chế phẩm và nồng độ cuối đã được xác minh theo quy trình cơ sở.')
    st.text_input('Tên thuốc (để ghi chú, không dùng để chọn liều)',placeholder='Ví dụ: norepinephrine',key='drug_note')
    a,b,c=st.columns(3)
    with a:weight=field('Cân nặng (kg)',60,step=.5,min_value=.1,max_value=400)
    with b:mg=field('Tổng lượng hoạt chất (mg)',4,step=.1,min_value=.000001,max_value=10000)
    with c:volume=field('Thể tích cuối (mL)',50,step=1,min_value=.01,max_value=2000)
    mode=st.radio('Chiều tính',['Liều → mL/giờ','mL/giờ → liều'],horizontal=True)
    try:
        if mode.startswith('Liều'):
            dose=field('Liều đã có y lệnh (mcg/kg/phút)',.1,step=.01,max_value=10000)
            res=infusion_rate(weight,mg,volume,dose)
            st.metric('Tốc độ tính được',f"{res['rate_ml_h']:.2f} mL/giờ")
            st.write(f"Nồng độ tính từ dữ liệu nhập: **{res['concentration_mcg_ml']:.3f} mcg/mL**")
        else:
            rate=field('Tốc độ truyền (mL/giờ)',4.5,step=.1,max_value=2000)
            dose=reverse_dose(weight,mg,volume,rate)
            st.metric('Liều quy đổi',f'{dose:.4f} mcg/kg/phút')
        st.code('mL/giờ = [liều (mcg/kg/phút) × cân nặng (kg) × 60] / nồng độ (mcg/mL)')
        st.error('TRƯỚC KHI ÁP DỤNG: đối chiếu loại thuốc, dạng muối/đơn vị hoạt chất, pha cuối, chỉ định, cân nặng sử dụng, y lệnh và bơm truyền; kiểm tra độc lập bởi nhân viên có thẩm quyền.')
    except ValueError as e:st.error(str(e))

if st.session_state.page=='home':home()
elif st.session_state.page=='scores':scores()
elif st.session_state.page=='abg':abg_view()
elif st.session_state.page=='pressors':pressors()
