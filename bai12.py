import streamlit as st
import pandas as pd
import plotly.graph_objects as go

def run():
    st.header("Bài 12. Đồ án Tích hợp - Nguyên mẫu AIDEOM-VN")
    st.info("Bảng điều khiển (Command Center) phục vụ Lãnh đạo so sánh 5 kịch bản phát triển kinh tế số 2026-2030.")
    
    # Lựa chọn Kịch bản
    scenarios = [
        "S1. Truyền thống (Ưu tiên phần cứng)", 
        "S2. Số hóa nhanh (Ưu tiên Dữ liệu)", 
        "S3. AI dẫn dắt (Ưu tiên Công nghệ lõi)", 
        "S4. Bao trùm số (Ưu tiên Xã hội)", 
        "S5. Tối ưu cân bằng (AIDEOM-VN Đề xuất)"
    ]
    selected = st.selectbox("📌 Tùy chọn kịch bản chính sách để xem dự báo 2030:", scenarios)
    
    # Dữ liệu giả lập dựa trên logic của các bài 1-10
    data = {
        "S1": {"GDP": "15.200", "Digital": "22%", "Gini": 0.42, "NetJob": "+1.2", "Emission": "Cao"},
        "S2": {"GDP": "16.800", "Digital": "28%", "Gini": 0.45, "NetJob": "+0.5", "Emission": "Trung bình"},
        "S3": {"GDP": "17.500", "Digital": "32%", "Gini": 0.48, "NetJob": "-0.2", "Emission": "Rất cao"},
        "S4": {"GDP": "15.800", "Digital": "25%", "Gini": 0.36, "NetJob": "+2.1", "Emission": "Thấp"},
        "S5": {"GDP": "17.100", "Digital": "30%", "Gini": 0.38, "NetJob": "+1.8", "Emission": "Thấp"}
    }
    
    # Trích xuất key (S1, S2...) từ lựa chọn
    scen_key = selected.split(".")[0]
    metrics = data[scen_key]
    
    st.subheader("1. Tổng quan các chỉ số vĩ mô dự báo (Năm 2030)")
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("GDP Dự báo (Nghìn tỷ)", metrics["GDP"], delta="Mục tiêu: 17.000")
    col2.metric("Tỷ trọng KT Số/GDP", metrics["Digital"], delta="Mục tiêu: 30%")
    col3.metric("Bất bình đẳng (Gini)", metrics["Gini"], delta="Càng thấp càng tốt", delta_color="inverse")
    col4.metric("Việc làm ròng tạo mới", f"{metrics['NetJob']} triệu", delta="An sinh xã hội")
    
    st.markdown("---")
    st.subheader("2. Biểu đồ Radar đánh giá toàn diện kịch bản")
    
    categories = ['Tăng trưởng GDP', 'Mức độ Số hóa', 'Bao trùm Xã hội', 'An toàn Việc làm', 'Bảo vệ Môi trường']
    
    # Điểm đánh giá (0-10) tương ứng với từng kịch bản
    if scen_key == "S1": scores = [6, 4, 5, 7, 4]
    elif scen_key == "S2": scores = [8, 8, 4, 5, 6]
    elif scen_key == "S3": scores = [10, 10, 3, 3, 3]
    elif scen_key == "S4": scores = [6, 6, 9, 9, 8]
    elif scen_key == "S5": scores = [9, 9, 8, 8, 8]
    
    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
          r=scores,
          theta=categories,
          fill='toself',
          name=selected,
          line_color='royalblue'
    ))
    fig.update_layout(
      polar=dict(
        radialaxis=dict(visible=True, range=[0, 10])
      ),
      showlegend=False,
      margin=dict(l=50, r=50, t=20, b=20)
    )
    st.plotly_chart(fig, use_container_width=True)
    
    if scen_key == "S5":
        st.success("🌟 Kịch bản S5 (Kết hợp TOPSIS và NSGA-II) mang lại sự đánh đổi tối ưu nhất giữa phát triển công nghệ AI và bảo đảm an sinh xã hội.")
    elif scen_key == "S3":
        st.error("⚠️ Kịch bản S3 đem lại tăng trưởng cao nhất nhưng tiềm ẩn rủi ro rất lớn về mất việc làm (NetJob âm) và gia tăng khoảng cách giàu nghèo.")