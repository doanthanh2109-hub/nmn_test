import streamlit as st
import pulp
import pandas as pd
import numpy as np

def run():
    st.header("Bài 10. Quy hoạch ngẫu nhiên hai giai đoạn (Stochastic Programming)")
    
    st.info("Mô hình giúp Chính phủ đưa ra Quyết định ban đầu (Here-and-now) và mức Điều chỉnh dự phòng (Wait-and-see) dựa trên 4 kịch bản toàn cầu.")
    
    st.subheader("1. Tham số Ngân sách Phân bổ")
    col1, col2 = st.columns(2)
    with col1:
        budget_stage1 = st.number_input("Ngân sách GĐ 1 tối đa (tỷ VND)", value=65000, step=1000)
    with col2:
        budget_stage2 = st.number_input("Ngân sách GĐ 2 (Quỹ dự phòng)", value=15000, step=1000)
        
    if st.button("Giải bài toán Đa Kịch Bản"):
        J = ['I', 'D', 'AI', 'H']
        S = ['s1', 's2', 's3', 's4'] # Lạc quan, Cơ sở, Bi quan, Khủng hoảng
        
        # Xác suất kịch bản
        p = {'s1': 0.30, 's2': 0.45, 's3': 0.20, 's4': 0.05}
        # Hệ số cơ bản
        beta = {'I': 1.00, 'D': 1.10, 'AI': 1.25, 'H': 0.95}
        
        # Ma trận hệ số theo kịch bản (wait-and-see)
        beta_s = {
            ('s1', 'I'): 1.25, ('s1', 'D'): 1.35, ('s1', 'AI'): 1.55, ('s1', 'H'): 1.05,
            ('s2', 'I'): 1.00, ('s2', 'D'): 1.10, ('s2', 'AI'): 1.25, ('s2', 'H'): 0.95,
            ('s3', 'I'): 0.75, ('s3', 'D'): 0.85, ('s3', 'AI'): 0.90, ('s3', 'H'): 1.00,
            ('s4', 'I'): 0.40, ('s4', 'D'): 0.50, ('s4', 'AI'): 0.55, ('s4', 'H'): 1.10
        }
        
        m = pulp.LpProblem("Stochastic_Budget", pulp.LpMaximize)
        
        # x là biến GĐ 1, y là biến GĐ 2 phụ thuộc vào kịch bản s
        x = pulp.LpVariable.dicts("x", J, lowBound=0)
        y = pulp.LpVariable.dicts("y", (S, J), lowBound=0)
        
        # Ràng buộc Giai đoạn 1
        m += pulp.lpSum(x[j] for j in J) <= budget_stage1, "Budget_Stage_1"
        
        # Ràng buộc Giai đoạn 2 (Áp dụng cho từng kịch bản)
        for s in S:
            m += pulp.lpSum(y[s][j] for j in J) <= budget_stage2, f"Budget_Stage_2_{s}"
            # Đầu tư AI mở rộng bị giới hạn bởi nền tảng nhân lực H ở GĐ 1
            m += y[s]['AI'] <= 0.5 * x['H'], f"AI_Needs_Human_{s}"
            
        # Hàm mục tiêu: EV (Expected Value)
        first_stage_obj = pulp.lpSum(beta[j] * x[j] for j in J)
        second_stage_obj = pulp.lpSum(p[s] * pulp.lpSum(beta_s[(s, j)] * y[s][j] for j in J) for s in S)
        
        m += first_stage_obj + second_stage_obj, "Total_Expected_GDP"
        
        m.solve(pulp.PULP_CBC_CMD(msg=False))
        
        if pulp.LpStatus[m.status] == 'Optimal':
            st.success(f"Tìm thấy chiến lược chống chịu rủi ro tối ưu! Tổng GDP kỳ vọng: **{pulp.value(m.objective):,.2f} tỷ VND**")
            
            st.subheader("2. Quyết định Giai đoạn 1 (Here-and-Now)")
            st.write("Số tiền cần giải ngân NGAY LẬP TỨC để xây dựng nền tảng:")
            res_x = [{"Hạng mục": j, "Phân bổ (tỷ VND)": x[j].varValue} for j in J]
            st.table(pd.DataFrame(res_x))
            
            st.subheader("3. Quyết định Giai đoạn 2 (Wait-and-See)")
            st.write("Cách sử dụng 15.000 tỷ dự phòng tùy thuộc vào diễn biến kinh tế thực tế:")
            res_y = []
            for s in S:
                row = {"Kịch bản kinh tế": s}
                for j in J:
                    row[f"Bơm thêm {j}"] = y[s][j].varValue
                res_y.append(row)
            st.dataframe(pd.DataFrame(res_y).style.format(precision=1))
        else:
            st.error("Không tìm thấy phương án tối ưu.")