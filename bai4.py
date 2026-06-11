import streamlit as st
import pulp
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

def run():
    st.header("Bài 4. Phân bổ ngân sách số theo Vùng (Mô hình LP)")
    
    st.subheader("1. Điều chỉnh tham số ngân sách")
    col1, col2 = st.columns(2)
    with col1:
        tong_ngan_sach = st.number_input("Tổng ngân sách quốc gia (tỷ VND)", value=50000, step=1000)
        san_nhan_luc = st.number_input("Sàn ngân sách nhân lực số (H) tối thiểu", value=12000, step=500)
    with col2:
        san_vung = st.number_input("Mức tối thiểu mỗi vùng nhận được", value=5000, step=500)
        tran_vung = st.number_input("Mức tối đa mỗi vùng được nhận", value=12000, step=500)

    st.subheader("2. Tham số chính sách")
    # Đưa tham số Lambda ra ngoài giao diện để người dùng tinh chỉnh
    lam = st.slider("Hệ số công bằng vùng miền (λ - Càng cao càng ép buộc cào bằng):", min_value=0.0, max_value=1.0, value=0.6, step=0.05)

    if st.button("Giải bài toán phân bổ"):
        regions = ['NMM', 'RRD', 'NCC', 'CH', 'SE', 'MD']
        items = ['I', 'D', 'AI', 'H']
        
        # Ma trận hệ số beta
        beta = {
            ('NMM','I'):1.15, ('NMM','D'):0.85, ('NMM','AI'):0.55, ('NMM','H'):1.30,
            ('RRD','I'):0.95, ('RRD','D'):1.25, ('RRD','AI'):1.40, ('RRD','H'):1.05,
            ('NCC','I'):1.05, ('NCC','D'):0.95, ('NCC','AI'):0.85, ('NCC','H'):1.15,
            ('CH','I'):1.20,  ('CH','D'):0.75,  ('CH','AI'):0.45,  ('CH','H'):1.35,
            ('SE','I'):0.90,  ('SE','D'):1.30,  ('SE','AI'):1.55,  ('SE','H'):1.00,
            ('MD','I'):1.10,  ('MD','D'):0.85,  ('MD','AI'):0.65,  ('MD','H'):1.25
        }
        
        D0 = {'NMM':38, 'RRD':78, 'NCC':55, 'CH':32, 'SE':82, 'MD':48}
        gamma = 0.002
        
        m = pulp.LpProblem('VN_Digital_Budget_Regions', pulp.LpMaximize)
        x = pulp.LpVariable.dicts('x', (regions, items), lowBound=0)
        
        m += pulp.lpSum(beta[(r,j)] * x[r][j] for r in regions for j in items), "Objective"
        
        m += pulp.lpSum(x[r][j] for r in regions for j in items) <= tong_ngan_sach, "C1"
        m += pulp.lpSum(x[r]['H'] for r in regions) >= san_nhan_luc, "C4"
        
        M_var = pulp.LpVariable('D_max')
        
        for r in regions:
            m += pulp.lpSum(x[r][j] for j in items) >= san_vung, f"C2_{r}"
            m += pulp.lpSum(x[r][j] for j in items) <= tran_vung, f"C3_{r}"
            m += D0[r] + gamma * x[r]['D'] <= M_var, f"C5_Upper_{r}"
            m += D0[r] + gamma * x[r]['D'] >= lam * M_var, f"C5_Lower_{r}"
            
        m.solve(pulp.PULP_CBC_CMD(msg=False))
        
        if pulp.LpStatus[m.status] == 'Optimal':
            st.success(f"Phân bổ thành công! Tổng GDP tăng thêm (Z*): **{pulp.value(m.objective):,.2f} tỷ VND**")
            
            res_matrix = []
            for r in regions:
                row = [x[r][j].varValue for j in items]
                res_matrix.append(row)
                
            df_res = pd.DataFrame(res_matrix, columns=items, index=regions)
            st.dataframe(df_res.style.format("{:.2f}"))
            
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.heatmap(df_res, annot=True, fmt=".0f", cmap="YlGnBu", ax=ax)
            ax.set_title("Ngân sách phân bổ (Tỷ VND)")
            st.pyplot(fig)
        else:
            st.error("Không tìm thấy phương án tối ưu. Hãy thử: \n1. Tăng mức tối đa (Trần vùng)\n2. Giảm hệ số công bằng (λ)")