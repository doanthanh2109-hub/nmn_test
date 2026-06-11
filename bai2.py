import streamlit as st
import pulp
import pandas as pd

def run():
    st.header("Bài 2. Quy hoạch tuyến tính phân bổ ngân sách số")
    
    # Tích hợp giao diện nhập liệu thủ công để linh hoạt thay đổi kịch bản
    st.subheader("Tham số ngân sách")
    col1, col2 = st.columns(2)
    with col1:
        total_budget = st.number_input("Tổng ngân sách (tỷ VND):", min_value=10000.0, value=100000.0, step=1000.0)
    with col2:
        tech_ratio = st.number_input("Tỷ lệ công nghệ chiến lược tối thiểu (%):", min_value=0.0, max_value=100.0, value=35.0, step=1.0)
    
    if st.button("Chạy mô hình tối ưu (PuLP)"):
        # Khởi tạo mô hình
        m = pulp.LpProblem('VN_Digital_Budget', pulp.LpMaximize)
        
        # Biến quyết định
        x1 = pulp.LpVariable('Ha_tang_so', lowBound=0)
        x2 = pulp.LpVariable('AI_Du_lieu', lowBound=0)
        x3 = pulp.LpVariable('Nhan_luc_so', lowBound=0)
        x4 = pulp.LpVariable('RnD_Cong_nghe', lowBound=0)
        
        # Hàm mục tiêu
        m += 0.85*x1 + 1.20*x2 + 0.95*x3 + 1.35*x4, "Z"
        
        # Ràng buộc
        m += x1 + x2 + x3 + x4 <= total_budget, "Tong_Ngan_Sach"
        m += x1 >= 25000, "San_Ha_Tang"
        m += x2 >= 15000, "San_AI"
        m += x3 >= 20000, "San_Nhan_Luc"
        m += x4 >= 10000, "San_RnD"
        m += x2 + x4 >= (tech_ratio/100.0) * (x1 + x2 + x3 + x4), "Ty_Trong_Cong_Nghe_Chien_Luoc"
        
        # Giải bài toán
        m.solve(pulp.PULP_CBC_CMD(msg=False))
        
        # Hiển thị kết quả
        if pulp.LpStatus[m.status] == 'Optimal':
            st.success(f"Tìm thấy phương án tối ưu! Tổng GDP kỳ vọng tăng thêm: **{pulp.value(m.objective):,.2f} tỷ VND**")
            
            res_data = {
                "Hạng mục": ["Hạ tầng số (I)", "AI & Dữ liệu (AI)", "Nhân lực số (H)", "R&D Công nghệ (R&D)"],
                "Phân bổ (tỷ VND)": [x1.varValue, x2.varValue, x3.varValue, x4.varValue]
            }
            st.table(pd.DataFrame(res_data))
            
            st.info(f"Giá đối ngẫu (Shadow Price) của Ngân sách tổng: {m.constraints['Tong_Ngan_Sach'].pi}")
        else:
            st.error("Bài toán không có nghiệm khả thi với các ràng buộc hiện tại. Hãy thử điều chỉnh lại ngân sách hoặc tỷ lệ!")