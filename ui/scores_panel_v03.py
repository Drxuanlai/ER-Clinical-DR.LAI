"""Compact, mobile-friendly scoring library. Nothing is silently scored as normal."""
import streamlit as st
from modules.scores_extended import (heart,wells_pe,perc,gbs,chads_vasc,chads_va,has_bled,
    cockcroft_gault,osmolarity,nihss_total,sofa_total,NIHSS_ITEMS,SOFA_COMPONENTS)

CATALOG = [
 ('GCS','Thần kinh','Ý thức (E/V/M)'),('qSOFA','Hồi sức','Đánh giá nhanh, không sàng lọc đơn độc'),
 ('NEWS2','Hồi sức','Cảnh báo sớm'),('CURB-65','Hô hấp','Viêm phổi cộng đồng'),
 ('HEART','Tim mạch','Đau ngực nghi ACS'),('Wells PE','Hô hấp','Xác suất PE trước xét nghiệm'),
 ('PERC','Hô hấp','Chỉ khi lâm sàng nguy cơ PE thấp'),('NIHSS','Thần kinh','Định lượng thiếu hụt thần kinh'),
 ('SOFA','Hồi sức','6 nhóm rối loạn chức năng cơ quan'),('Glasgow-Blatchford','Tiêu hóa','Xuất huyết tiêu hóa trên'),
 ('CHA₂DS₂-VASc','Tim mạch','Rung nhĩ: nguy cơ đột quỵ'),('HAS-BLED','Tim mạch','Yếu tố nguy cơ xuất huyết'),
 ('CrCl Cockcroft–Gault','Chuyển hóa','Ước tính độ thanh thải creatinin'),
 ('Osmolality','Chuyển hóa','Áp lực thẩm thấu tính toán')]
SOURCES={
 'NIHSS':'https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale',
 'NEWS2':'https://www.rcplondon.ac.uk/resources/national-early-warning-score-news-2/',
 'Wells PE':'https://www.jacc.org/doi/10.1016/j.jacc.2025.11.005',
 'PERC':'https://www.jacc.org/doi/10.1016/j.jacc.2025.11.005',
 'Glasgow-Blatchford':'https://handbook.ggcmedicines.org.uk/guidelines/gastrointestinal-system/glasgow-blatchford-score/',
 'CHA₂DS₂-VASc':'https://academic.oup.com/eurheartj/article/45/36/3314/7738779',
}

def checkbox(text,key=None):return st.checkbox(text,key=key)
def num(label,lo=0.,hi=500.,value=None,step=1.,help=None):
    return st.number_input(label,min_value=float(lo),max_value=float(hi),value=None if value is None else float(value),step=float(step),help=help)
def required(*values):
    if any(v is None for v in values):
        st.info('Nhập đủ thông số bắt buộc để hiển thị điểm. Mục chưa đánh giá không được tự tính là bình thường.')
        return False
    return True

def result(label,val,suffix='',caption=None):
    st.metric(label,f'{val:g}{suffix}' if isinstance(val,(float,int)) else str(val))
    if caption:st.info(caption)

def render(legacy_scores):
    st.header('📋 Thang điểm cấp cứu')
    st.caption('Tra nhanh theo bệnh cảnh · Công thức cố định · Người lớn · Không dùng điểm đơn độc để quyết định xuất viện, chẩn đoán hoặc điều trị')
    q=st.text_input('🔎 Tìm thang điểm / bệnh cảnh',placeholder='Ví dụ: PE, đau ngực, đột quỵ, xuất huyết...')
    tabs=['Tất cả','⭐ Yêu thích','Tim mạch','Thần kinh','Hô hấp','Hồi sức','Tiêu hóa','Chuyển hóa']
    category=st.selectbox('Nhóm',tabs,label_visibility='collapsed')
    if 'score_favorites' not in st.session_state:st.session_state.score_favorites=['NEWS2','GCS','HEART','Wells PE']
    query=q.strip().casefold()
    entries=[item for item in CATALOG if (category=='Tất cả' or (category=='⭐ Yêu thích' and item[0] in st.session_state.score_favorites) or item[1]==category) and (not query or query in (' '.join(item)).casefold())]
    if not entries:
        st.info('Không tìm thấy thang điểm.');return
    options=[item[0] for item in entries]
    active=st.session_state.get('er_score_selected')
    if active not in options:active=options[0]
    selected=st.selectbox('Chọn công cụ',options,index=options.index(active),key='score_selector_v03')
    st.session_state.er_score_selected=selected
    fav=selected in st.session_state.score_favorites
    if st.button('★ Bỏ ghim yêu thích' if fav else '☆ Ghim yêu thích',key='score_pin_v03'):
        if fav:st.session_state.score_favorites.remove(selected)
        else:st.session_state.score_favorites.append(selected)
        st.rerun()
    st.divider()
    if selected in ('GCS','qSOFA','NEWS2','CURB-65'):
        st.caption('Bốn công cụ gốc được giữ nguyên từ v0.2.')
        # Existing app scorer uses a selectbox for legacy 4. It is deliberately kept unchanged.
        legacy_scores(embedded=True,forced_name=selected)
        return
    st.subheader(selected)
    if selected=='HEART':
        st.warning('Chỉ dùng trong đúng bối cảnh đánh giá đau ngực nghi ACS; không thay ECG nối tiếp, hs-troponin và đánh giá cấp cứu.')
        h=st.selectbox('History – mức nghi ngờ dựa vào bệnh sử',[0,1,2],index=None,format_func=lambda n:['Ít nghi ngờ','Trung gian','Rất nghi ngờ'][n])
        e=st.selectbox('ECG',[0,1,2],index=None,format_func=lambda n:['Bình thường','Biến đổi tái cực không đặc hiệu','ST chênh đáng kể'][n])
        age=num('Tuổi (năm)',18,120)
        risks=num('Số yếu tố nguy cơ tim mạch HEART',0,12,step=1)
        cad=checkbox('Có bệnh xơ vữa động mạch đã biết')
        trop=st.selectbox('Troponin so với ULN của đúng xét nghiệm',[0,1,2],index=None,format_func=lambda n:['≤ ULN','>1–3 × ULN','>3 × ULN'][n])
        if required(h,e,age,risks,trop):
            score=heart(h,e,age,int(risks),cad,trop)
            result('HEART',score,'/10','Điểm chỉ có giá trị trong đường chẩn đoán phù hợp; không dùng đơn độc để loại trừ ACS.')
    elif selected=='Wells PE':
        labels=['Dấu hiệu lâm sàng DVT','PE nhiều khả năng hơn chẩn đoán khác','Mạch >100/phút','Bất động ≥3 ngày hoặc phẫu thuật 4 tuần qua','Tiền sử DVT/PE','Ho ra máu','Ung thư hoạt động']
        answers=[checkbox(x) for x in labels]
        score=wells_pe(*answers);result('Wells PE (3 mức / 2 mức)',score)
        st.caption('Phân loại 2 mức: >4 PE likely; ≤4 PE unlikely. Không đồng nghĩa loại trừ PE; phối hợp xác suất trước xét nghiệm và chiến lược xét nghiệm phù hợp.')
    elif selected=='PERC':
        low=st.checkbox('Bác sĩ đã xác định xác suất PE trước xét nghiệm THẤP',value=False)
        age=num('Tuổi',18,120);hr=num('Mạch /phút',0,250);spo2=num('SpO₂ khí phòng (%)',0,100)
        fields=['Sưng một chân','Ho ra máu','Phẫu thuật/chấn thương gần đây (theo tiêu chí PERC)','Tiền sử DVT/PE','Sử dụng hormone ngoại sinh']
        flags=[checkbox(s) for s in fields]
        if required(age,hr,spo2):
            d=perc(age,hr,spo2,*flags)
            st.write('Tiêu chí dương tính: '+(', '.join(k for k,v in d.items() if v) or 'Không có'))
            if not low:st.warning('CHƯA ĐỦ ĐIỀU KIỆN ÁP DỤNG PERC: xác suất lâm sàng thấp chưa được xác nhận.')
            elif any(d.values()):st.warning('PERC dương tính: không dùng quy tắc này để loại trừ PE.')
            else:st.success('PERC âm tính trong bối cảnh xác suất trước xét nghiệm thấp đã xác nhận. Cần đối chiếu quy trình PE của cơ sở.')
        st.caption('Không dùng PERC cho người có xác suất trước xét nghiệm trung bình/cao, hoặc tình huống đặc biệt ngoài phạm vi thẩm định.')
    elif selected=='Glasgow-Blatchford':
        u=num('Urê máu (mmol/L; KHÔNG PHẢI BUN mg/dL)',0,100,step=.1)
        sex=st.selectbox('Nhóm giới tính dùng để phân tầng Hb theo GBS',['Nam','Nu'],index=None,format_func=lambda x:'Nam' if x=='Nam' else 'Nữ')
        hb=num('Hemoglobin (g/dL)',0,25,step=.1)
        sbp=num('HATT (mmHg)',0,300);pulse=num('Mạch (/phút)',0,250)
        labels=['Đi ngoài phân đen','Ngất','Bệnh gan','Suy tim']
        flags=[checkbox(s) for s in labels]
        if required(u,sex,hb,sbp,pulse):
            v=gbs(u,hb,sex,sbp,pulse,*flags)
            result('Glasgow-Blatchford',v,'/23','GBS 0–1 chỉ hỗ trợ xác định nhóm nguy cơ rất thấp trong bối cảnh phù hợp; quyết định ra viện cần các điều kiện an toàn khác.')
    elif selected=='CHA₂DS₂-VASc':
        age=num('Tuổi',18,120)
        labels=['Suy tim','Tăng huyết áp','Đái tháo đường','Đột quỵ/TIA/thuyên tắc trước đây','Bệnh mạch máu','Giới nữ (thành phần sex của CHA₂DS₂-VASc)']
        flags=[checkbox(s) for s in labels]
        if required(age):
            v=chads_vasc(age,flags[0],flags[1],flags[2],flags[3],flags[4],flags[5]);result('CHA₂DS₂-VASc',v,'/9')
            st.caption(f'CHA₂DS₂-VA (ESC 2024, không dùng điểm giới tính): {chads_va(age,*flags[:5])}/8. Không tự quyết định chống đông chỉ từ điểm.')
    elif selected=='HAS-BLED':
        labels=['Huyết áp tâm thu >160 mmHg không kiểm soát','Chức năng thận bất thường theo định nghĩa HAS-BLED','Chức năng gan bất thường theo định nghĩa HAS-BLED','Tiền sử đột quỵ','Tiền sử/xu hướng xuất huyết','INR dao động (chỉ khi dùng VKA)','Tuổi >65','Dùng thuốc tăng nguy cơ chảy máu (NSAID/kháng kết tập)','Rượu quá mức (theo định nghĩa thang điểm)']
        flags=[checkbox(s) for s in labels]
        score=has_bled(*flags);result('HAS-BLED',score,'/9','Điểm cao gợi ý cần điều chỉnh yếu tố nguy cơ và theo dõi; không phải lý do độc lập để từ chối chống đông.')
    elif selected=='CrCl Cockcroft–Gault':
        age=num('Tuổi (≥18)',18,120);weight=num('Cân nặng dùng tính toán (kg)',1,350,step=.1)
        sex=st.selectbox('Giới tính sử dụng trong công thức',['Nam','Nu'],index=None,format_func=lambda s:'Nam' if s=='Nam' else 'Nữ')
        units=st.radio('Đơn vị creatinin',['µmol/L','mg/dL'],horizontal=True)
        scr=num('Creatinin huyết thanh',0.01,2500,step=.1)
        if required(age,weight,sex,scr):
            v=cockcroft_gault(age,weight,scr,sex,'umol/L' if units=='µmol/L' else 'mg/dL')
            result('CrCl Cockcroft–Gault',round(v,1),' mL/phút','Phụ thuộc lựa chọn cân nặng thực/IBW/AdjBW, đặc biệt béo phì hoặc thiếu cân; không đáng tin khi creatinin thay đổi nhanh/AKI.')
    elif selected=='Osmolality':
        na=num('Na⁺ (mmol/L)',0,220,step=.1);gluc_unit=st.radio('Đơn vị glucose',['mmol/L','mg/dL'],horizontal=True)
        glu=num('Glucose',0,1500,step=.1);urea_present=checkbox('Có urê/BUN để tính osmolality tổng')
        u=None; uunit='mmol/L'
        if urea_present:
            uunit=st.radio('Đơn vị urê',['mmol/L','BUN mg/dL'],horizontal=True)
            u=num('Urê hoặc BUN theo đơn vị đã chọn',0,300,step=.1)
        if required(na,glu) and (not urea_present or required(u)):
            data=osmolarity(na,glu,u,gluc_unit,uunit)
            result('Effective osmolality (2Na + glucose)',round(data['effective'],1),' mOsm/kg')
            if data['calculated'] is not None:result('Calculated total osmolarity',round(data['calculated'],1),' mOsm/L')
            st.caption('Đây là giá trị TÍNH TOÁN, không phải osmolality đo trực tiếp; không suy osmolar gap nếu thiếu kết quả đo.')
    elif selected=='NIHSS':
        st.warning('NIHSS cần khám trực tiếp theo quy trình chuẩn. Mỗi mục bên dưới phải được chấm sau khám; trường hợp không thể đánh giá (UN) cần ghi riêng và không tính 0.')
        st.markdown('[Hướng dẫn và biểu mẫu NIHSS chính thức (NINDS)](https://www.ninds.nih.gov/health-information/stroke/assess-and-treat/nih-stroke-scale)')
        vals={}
        for key,label,upper in NIHSS_ITEMS:
            opts=[None]+list(range(upper+1))
            v=st.selectbox(f'{key} · {label}',opts,index=0,format_func=lambda x:'Chưa đánh giá' if x is None else str(x),key='nihss_'+key)
            vals[key]=v
        try:result('NIHSS',nihss_total(vals),'/42','Không lấy tổng khi bất kỳ mục nào chưa đánh giá; các mục có quy tắc UN cần ghi rõ.')
        except ValueError:st.info(f'Đã chấm {sum(v is not None for v in vals.values())}/{len(vals)} mục. Chưa xuất tổng NIHSS.')
    elif selected=='SOFA':
        st.warning('Phiếu này để nhập điểm từng cơ quan sau khi áp dụng đúng bảng SOFA chuẩn; KHÔNG tự suy điểm khi thiếu PaO₂/FiO₂, tiểu cầu, bilirubin, MAP/vận mạch, GCS, creatinin/nước tiểu.')
        help_text={'Ho hap':'PaO₂/FiO₂; điểm 3–4 có điều kiện hỗ trợ hô hấp trong SOFA cổ điển.',
          'Dong mau':'Tiểu cầu (×10³/µL).','Gan':'Bilirubin (mg/dL hoặc µmol/L, chú ý đổi đơn vị).',
          'Tim mach':'MAP và thuốc vận mạch: ĐÚNG liều, đơn vị và thời gian dùng.',
          'Than kinh':'GCS thực sự đánh giá được, chú ý an thần/NKQ.','Than':'Creatinin hoặc lượng nước tiểu; cân nhắc AKI.'}
        values={}
        for title in SOFA_COMPONENTS:
            values[title]=st.selectbox(f'{title} · 0–4', [None,0,1,2,3,4],index=0,format_func=lambda n:'Chưa chấm' if n is None else str(n),help=help_text[title],key='sofa_'+title)
        try:result('SOFA',sofa_total(values),'/24','Tổng điểm chỉ được tính khi cả sáu thành phần đã được chấm đúng theo bảng chuẩn.')
        except ValueError:st.info('Chưa đủ thành phần SOFA. Không mặc định các cơ quan chưa đánh giá là bình thường.')
    if selected in SOURCES:st.markdown('[Tài liệu tham khảo cho công cụ này]('+SOURCES[selected]+')')
    st.caption('ER Clinical Copilot v0.3 · Chưa được thẩm định để dùng như công cụ duy nhất trong quyết định lâm sàng.')
