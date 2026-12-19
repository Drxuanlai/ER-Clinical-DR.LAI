import streamlit as st
from modules.calculators import gcs,qsofa,curb65,news2,abg,infusion_rate,reverse_dose
from modules.abg_advanced import analyze_abg, parse_number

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
    cards=[('📋  Thang điểm','14 công cụ · tìm theo bệnh cảnh','scores',True),('💉  Liều thuốc','Theo cân nặng, chức năng thận và chỉ định','meds',False),('💧  Vận mạch','Quy đổi mcg/kg/phút ↔ mL/giờ','pressors',True),('⚗️  Khí máu','pH · PaCO₂ · HCO₃⁻ · AG · Winter','abg',True),('♡  ECG nhanh','Nhịp · QRS · QTc · ST–T','ecg',False),('📖  Phác đồ cấp cứu','Checklist theo bệnh cảnh','protocols',False)]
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

def scores_legacy(embedded=False,forced_name=None):
    if not embedded:
        top('📋 Thang điểm cấp cứu')

    name=forced_name if forced_name is not None else st.selectbox('Chọn thang điểm',['GCS','qSOFA','NEWS2','CURB-65'])
    if name=='GCS':
        a,b,c=st.columns(3)
        with a: e=st.selectbox('Mở mắt (E)',[4,3,2,1],index=None,placeholder='Chưa đánh giá',format_func=lambda v:{4:'4 · Tự nhiên',3:'3 · Khi gọi',2:'2 · Khi đau',1:'1 · Không'}[v])
        with b: v=st.selectbox('Lời nói (V)',[5,4,3,2,1],index=None,placeholder='Chưa đánh giá',format_func=lambda x:{5:'5 · Định hướng',4:'4 · Lú lẫn',3:'3 · Từ không phù hợp',2:'2 · Âm không hiểu',1:'1 · Không'}[x])
        with c: m=st.selectbox('Vận động (M)',[6,5,4,3,2,1],index=None,placeholder='Chưa đánh giá',format_func=lambda x:{6:'6 · Làm theo lệnh',5:'5 · Định vị đau',4:'4 · Rút chi',3:'3 · Gấp bất thường',2:'2 · Duỗi bất thường',1:'1 · Không'}[x])
        if all(x is not None for x in (e,v,m)):
            st.metric('GCS',f'{gcs(e,v,m)}/15')
            st.caption(f'E{e} V{v} M{m}. Khi không đánh giá được do NKQ/an thần, không tự chấm V=1; ghi thành phần không kiểm tra được.')
            from ui.scores_panel_v03 import show_next_steps
            show_next_steps('GCS',gcs(e,v,m),contributors=[f'Mở mắt E{e}', f'Lời nói V{v}', f'Vận động M{m}'])
        else:st.info('Chưa đánh giá đủ E/V/M: không tự mặc định GCS 15.')
    elif name=='qSOFA':
        a,b=st.columns(2)
        with a: rr=field('Nhịp thở /phút',20,max_value=100)
        with b: sbp=field('Huyết áp tâm thu mmHg',120,max_value=300)
        altered=st.selectbox('Thay đổi ý thức (GCS <15)', ['Chưa đánh giá','Không','Có'],index=0)
        if altered=='Chưa đánh giá':
            st.info('Chưa đánh giá ý thức: không xuất qSOFA.')
            return
        score=qsofa(rr,sbp,altered=='Có');st.metric('qSOFA',f'{score}/3')
        st.caption('qSOFA không được dùng một mình để loại trừ hoặc sàng lọc nhiễm khuẩn huyết.')
        from ui.scores_panel_v03 import show_next_steps
        show_next_steps('qSOFA',score,contributors=([f'Nhịp thở {rr:g}/phút ≥22' ] if rr >= 22 else []) + ([f'HATT {sbp:g} mmHg ≤100'] if sbp <= 100 else []) + (['Thay đổi ý thức'] if altered=='Có' else []))
    elif name=='CURB-65':
        confusion_state=st.selectbox('Lú lẫn mới xuất hiện', ['Chưa đánh giá','Không','Có'],index=0)
        c=(confusion_state=='Có')
        a,b,d=st.columns(3)
        with a: u=field('Urê (mmol/L)',5,step=.1,max_value=100)
        with b: rr=field('Nhịp thở /phút',18,max_value=100)
        with d: age=st.number_input('Tuổi',min_value=0,max_value=120,value=60)
        a,b=st.columns(2)
        with a: sbp=field('HATT mmHg',120,max_value=300)
        with b: dbp=field('HATTr mmHg',80,max_value=200)
        if confusion_state=='Chưa đánh giá':
            st.info('Chưa đánh giá lú lẫn mới: không xuất CURB-65.')
            return
        st.metric('CURB-65',f'{curb65(c,u,rr,sbp,dbp,age)}/5')
        st.caption('Dùng trong đánh giá viêm phổi mắc phải cộng đồng ở người lớn; không thay thế đánh giá mức độ nặng và chỉ định nhập viện.')
        from ui.scores_panel_v03 import show_next_steps
        show_next_steps('CURB-65',curb65(c,u,rr,sbp,dbp,age),contributors=(['Lú lẫn mới: +1'] if c else []) + ([f'Urê {u:g} mmol/L >7: +1'] if u > 7 else []) + ([f'Nhịp thở {rr:g}/phút ≥30: +1'] if rr >= 30 else []) + ([f'Huyết áp {sbp:g}/{dbp:g} mmHg (HATT <90 hoặc HATTr ≤60): +1'] if sbp < 90 or dbp <= 60 else []) + ([f'Tuổi {age} ≥65: +1'] if age >= 65 else []))
    else:
        a,b,c=st.columns(3)
        with a: rr=field('Nhịp thở /phút',18,max_value=100);spo2=field('SpO₂ (%)',97,max_value=100)
        with b: sbp=field('HATT (mmHg)',120,max_value=300);pulse=field('Mạch /phút',85,max_value=250)
        with c:temp=field('Nhiệt độ °C',37,step=.1,min_value=25,max_value=45)
        oxygen_state=st.selectbox('Đang thở oxy bổ sung', ['Chưa đánh giá','Không','Có'],index=0)
        alert_state=st.selectbox('Ý thức: tỉnh táo hoàn toàn / thay đổi ý thức mới', ['Chưa đánh giá','Tỉnh táo','Thay đổi ý thức mới'],index=0)
        if 'Chưa đánh giá' in (oxygen_state,alert_state):
            st.info('Chưa xác nhận oxy bổ sung và ý thức: không xuất NEWS2.')
            return
        oxygen=(oxygen_state=='Có');alert=(alert_state=='Tỉnh táo')
        scale=st.radio('Thang SpO₂',['Scale 1','Scale 2 (chỉ khi bác sĩ chỉ định, mục tiêu 88–92%)'],horizontal=False)
        score,parts=news2(rr,spo2,oxygen,sbp,pulse,temp,alert,1 if scale.startswith('Scale 1') else 2)
        st.metric('NEWS2',score);st.dataframe([{'Thông số':k,'Điểm':v} for k,v in parts.items()],hide_index=True,use_container_width=True)
        if score>=7:st.warning('NEWS2 ≥7: mức nguy cơ cao theo NEWS2; đánh giá và đáp ứng theo quy trình đơn vị.')
        elif score>=5 or 3 in parts.values():st.info('NEWS2 cần đánh giá đáp ứng lâm sàng; một thông số đạt 3 điểm cũng cần chú ý.')
        st.caption('Scale 2 không áp dụng mặc định cho mọi người bệnh COPD. Tham khảo NEWS2 RCP.')
        from ui.scores_panel_v03 import show_next_steps
        show_next_steps('NEWS2',score,single_parameter_3=(3 in parts.values()),contributors=[f'{k}: {v} điểm' for k,v in parts.items() if v>0])

def abg_view():
    top('⚗️ Phân tích khí máu · v0.2')
    st.caption('Nhập số thập phân với dấu phẩy hoặc dấu chấm. pH giữ nguyên ba chữ số (ví dụ 7,497). Các công thức bù trừ là ước lượng.')
    a,b,c=st.columns(3)
    with a: ph_text=st.text_input('pH',value='7,400',key='abg_ph_text',help='Nhập 7,497 hoặc 7.497; không tự làm tròn.')
    with b: co2_text=st.text_input('PaCO₂ (mmHg)',value='40',key='abg_co2_text')
    with c: hco3_text=st.text_input('HCO₃⁻ (mmol/L)',value='24',key='abg_hco3_text')
    with st.expander('Điện giải, lactate và albumin (tùy chọn)',expanded=True):
        has_electrolytes=st.checkbox('Có Na⁺ và Cl⁻ để tính AG',value=False)
        if has_electrolytes:
            c1,c2=st.columns(2)
            with c1:na_text=st.text_input('Na⁺ (mmol/L)',value='140')
            with c2:cl_text=st.text_input('Cl⁻ (mmol/L)',value='104')
        has_albumin=st.checkbox('Có albumin (g/dL)',disabled=not has_electrolytes)
        if has_electrolytes and has_albumin:albumin_text=st.text_input('Albumin (g/dL)',value='4,0')
        c1,c2=st.columns(2)
        with c1:
            has_k=st.checkbox('Có kali máu')
            if has_k:k_text=st.text_input('K⁺ (mmol/L)',value='4,0')
        with c2:
            has_lac=st.checkbox('Có lactate')
            if has_lac:lactate_text=st.text_input('Lactate (mmol/L)',value='1,0')
    try:
        ph=parse_number(ph_text,'pH')
        paco2=parse_number(co2_text,'PaCO₂')
        hco3=parse_number(hco3_text,'HCO₃⁻')
        na=parse_number(na_text,'Na⁺') if has_electrolytes else None
        cl=parse_number(cl_text,'Cl⁻') if has_electrolytes else None
        albumin=parse_number(albumin_text,'Albumin') if has_electrolytes and has_albumin else None
        k=parse_number(k_text,'K⁺') if has_k else None
        lac=parse_number(lactate_text,'Lactate') if has_lac else None
        r=analyze_abg(ph,paco2,hco3,na=na,cl=cl,albumin=albumin,k=k,lactate=lac)
        st.subheader('1. Kết luận toan–kiềm')
        st.markdown(f'**{r["ph_state"]} — {r["primary"]}**')
        st.write(r['primary_detail'])
        st.subheader('2. Bù trừ dự kiến')
        if r['compensations']:
            for comp in r['compensations']:
                st.markdown(f'**{comp["name"]}**')
                st.write(f'Dự kiến: **{comp["expected"]:g} {comp["unit"]}** · Khoảng ước lượng: **{comp["low"]:g}–{comp["high"]:g} {comp["unit"]}** · Thực tế: **{comp["measured"]:g} {comp["unit"]}**')
                st.caption('Công thức: '+comp['formula'])
                if comp['state']=='WITHIN_EXPECTED':st.success('Trong khoảng bù trừ ước lượng của giả thuyết này.')
                elif comp['state']=='BELOW_EXPECTED':st.warning('THẤP hơn khoảng dự kiến: cân nhắc thêm rối loạn phối hợp.')
                else:st.warning('CAO hơn khoảng dự kiến: cân nhắc thêm rối loạn phối hợp.')
        else:st.info('Không áp dụng an toàn công thức bù trừ đơn thuần cho mẫu này.')
        st.subheader('3. Anion gap và điện giải')
        if 'ag' in r:
            g=r['ag']
            st.metric('AG = Na⁺ − (Cl⁻ + HCO₃⁻), không K⁺',f'{g["value"]:g} mmol/L')
            st.write(g['interpretation'])
            st.caption(g['reference'])
            if g['corrected'] is not None:st.metric('AG hiệu chỉnh albumin',f'{g["corrected"]:g} mmol/L')
            else:st.caption('Chưa có albumin; AG chưa hiệu chỉnh.')
        else:st.info('Nhập Na⁺ và Cl⁻ để tính AG.')
        for note in r['notes']:st.info(note)
        for alert in r['alerts']:st.warning(alert)
        with st.expander('Kiểm tra tính nhất quán của ba thông số'):
            st.write(f'pH tính lại theo Henderson–Hasselbalch ≈ {r["ph_calculated"]:.3f}; chênh so với pH nhập: {r["ph_delta"]:.3f}.')
            st.caption('HCO₃⁻ trên nhiều máy khí máu được tính từ pH/PaCO₂; kiểm tra này không phải xác minh độc lập.')
        st.caption('Chỉ áp dụng cho mẫu khí máu động mạch người lớn. Không tự xác định nguyên nhân hoặc phác đồ điều trị. Cần bệnh sử, thông khí/oxy, điều trị đang dùng, xét nghiệm và quy trình cơ sở.')
    except ValueError as exc:st.error(str(exc))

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

def scores():
    top('📋 Thang điểm cấp cứu')
    from ui.scores_panel_v03 import render
    render(scores_legacy)

if st.session_state.page=='home':home()
elif st.session_state.page=='scores':scores()
elif st.session_state.page=='abg':abg_view()
elif st.session_state.page=='pressors':pressors()
