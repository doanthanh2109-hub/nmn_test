import streamlit as st
import numpy as np
import pandas as pd

def run():
    st.header("Bài 6. Xếp hạng 6 vùng kinh tế bằng TOPSIS")
    
    try:
        df = pd.read_csv('data/vietnam_regions_2024.csv')
    except FileNotFoundError:
        st.error("Chưa tìm thấy file vietnam_regions_2024.csv trong thư mục data/")
        return
        
    st.subheader("1. Dữ liệu gốc 6 vùng")
    st.dataframe(df, use_container_width=True)
    
    st.subheader("2. Điều chỉnh Trọng số Chuyên gia")
    col1, col2 = st.columns(2)
    with col1:
        w1 = st.number_input("GRDP/người", value=0.10, step=0.01)
        w2 = st.number_input("FDI", value=0.10, step=0.01)
        w3 = st.number_input("Digital Index", value=0.15, step=0.01)
        w4 = st.number_input("AI Readiness", value=0.20, step=0.01)
    with col2:
        w5 = st.number_input("Lao động qua ĐT", value=0.15, step=0.01)
        w6 = st.number_input("R&D/GRDP", value=0.15, step=0.01)
        w7 = st.number_input("Internet", value=0.05, step=0.01)
        w8 = st.number_input("Gini (Chi phí)", value=0.10, step=0.01)
        
    if st.button("Xếp hạng bằng thuật toán TOPSIS"):
        criteria = [
            'grdp_per_capita_million_VND', 'fdi_registered_billion_USD',
            'digital_index_0_100', 'ai_readiness_0_100',
            'trained_labor_pct', 'rd_intensity_pct',
            'internet_penetration_pct', 'gini_coef'
        ]
        
        # Gini là False (tiêu chí chi phí: càng thấp càng tốt)
        is_benefit = np.array([True, True, True, True, True, True, True, False])
        w = np.array([w1, w2, w3, w4, w5, w6, w7, w8])
        
        X = df[criteria].values.astype(float)
        
        # 1. Chuẩn hóa Vector
        R = X / np.sqrt((X**2).sum(axis=0))
        
        # 2. Nhân trọng số
        V = R * w
        
        # 3. Giải pháp lý tưởng (A*) và phản lý tưởng (A-)
        A_star = np.where(is_benefit, V.max(axis=0), V.min(axis=0))
        A_neg = np.where(is_benefit, V.min(axis=0), V.max(axis=0))
        
        # 4. Khoảng cách
        S_star = np.sqrt(((V - A_star)**2).sum(axis=1))
        S_neg = np.sqrt(((V - A_neg)**2).sum(axis=1))
        
        # 5. Hệ số gần gũi C*
        C_star = S_neg / (S_star + S_neg)
        df['TOPSIS_Score'] = C_star
        
        res_df = df[['region_name_vi', 'TOPSIS_Score']].sort_values(by='TOPSIS_Score', ascending=False).reset_index(drop=True)
        res_df.index += 1
        
        st.subheader("3. Kết quả xếp hạng Vùng ưu tiên AI")
        st.dataframe(res_df.style.format({"TOPSIS_Score": "{:.4f}"}), use_container_width=True)