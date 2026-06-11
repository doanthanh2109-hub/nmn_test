import streamlit as st
import pulp
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def run():
    st.header("Bài 9. Tác động AI tới thị trường lao động Việt Nam")
    
    st.subheader("1. Tham số ngân sách và Mô hình")
    total_budget = st.number_input("Tổng ngân sách đầu tư AI & Đào tạo (tỷ VND)", value=30000, step=1000)
    
    # Dữ liệu 8 ngành
    sectors = [
        "Nông-Lâm-Thủy sản", "CN chế biến chế tạo", "Xây dựng", 
        "Bán buôn bán lẻ", "Tài chính-Ngân hàng", "Logistics-Vận tải", 
        "CNTT-Truyền thông", "Giáo dục-Đào tạo"
    ]
    
    risk = np.array([0.18, 0.42, 0.25, 0.38, 0.52, 0.35, 0.28, 0.22])
    a1 = np.array([8.5, 32.5, 12.8, 22.4, 45.8, 28.5, 62.5, 18.5])
    b1 = np.array([45, 28, 35, 32, 22, 30, 20, 55])
    c1 = np.array([5.2, 62.4, 18.5, 48.2, 72.5, 42.8, 32.5, 12.5])
    d1 = np.array([50, 32, 42, 38, 26, 36, 24, 62])

    if st.button("Chạy mô phỏng (PuLP)"):
        m = pulp.LpProblem("Labor_AI_Impact", pulp.LpMaximize)
        
        x_AI = pulp.LpVariable.dicts("AI", range(8), lowBound=0)
        x_H = pulp.LpVariable.dicts("H", range(8), lowBound=0)
        
        m += pulp.lpSum(x_AI[i] + x_H[i] for i in range(8)) <= total_budget, "TotalBudget"
        
        net_jobs = []
        for i in range(8):
            new_job = a1[i] * x_AI[i]
            upgrade_job = b1[i] * x_H[i]
            displaced_job = c1[i] * risk[i] * x_AI[i]
            retrain_cap = d1[i] * x_H[i]
            
            net_job = new_job + upgrade_job - displaced_job
            net_jobs.append(net_job)
            
            m += net_job >= 0, f"NetJob_NonNegative_{i}"
            m += displaced_job <= retrain_cap, f"Retrain_Capacity_{i}"
            
        m += pulp.lpSum(net_jobs), "Objective_Max_NetJob"
        
        m.solve(pulp.PULP_CBC_CMD(msg=False))
        
        if pulp.LpStatus[m.status] == 'Optimal':
            st.success(f"Tối ưu thành công! Tổng số việc làm ròng tạo thêm: **{pulp.value(m.objective):,.0f} việc làm**")
            
            res = []
            for i in range(8):
                # Ép kiểu float và làm tròn 1 chữ số thập phân bằng Python nguyên thủy
                val_AI = float(x_AI[i].varValue)
                val_H = float(x_H[i].varValue)
                v_new = float(a1[i] * val_AI)
                v_upg = float(b1[i] * val_H)
                v_dis = float(c1[i] * risk[i] * val_AI)
                v_net = v_new + v_upg - v_dis
                
                res.append({
                    "Ngành": sectors[i],
                    "Đầu tư AI (tỷ)": round(val_AI, 1),
                    "Đầu tư Đào tạo (tỷ)": round(val_H, 1),
                    "Việc làm mới": round(v_new, 1),
                    "Việc làm nâng cấp": round(v_upg, 1),
                    "Mất việc do TĐH": round(v_dis, 1),
                    "Net Job": round(v_net, 1)
                })
            
            # Đưa vào DataFrame và hiển thị trực tiếp (Không gọi lệnh .style)
            df_res = pd.DataFrame(res)
            st.dataframe(df_res, use_container_width=True)
            
            # Vẽ biểu đồ
            st.subheader("2. Biểu đồ Phân bổ Ngân sách AI vs Đào tạo")
            fig, ax = plt.subplots(figsize=(10, 5))
            x = np.arange(len(sectors))
            width = 0.35
            ax.bar(x - width/2, df_res['Đầu tư AI (tỷ)'], width, label='Đầu tư công nghệ (AI)', color='#1f77b4')
            ax.bar(x + width/2, df_res['Đầu tư Đào tạo (tỷ)'], width, label='Đào tạo lại (H)', color='#ff7f0e')
            ax.set_xticks(x)
            ax.set_xticklabels(sectors, rotation=45, ha='right')
            ax.set_ylabel("Tỷ VND")
            ax.legend()
            st.pyplot(fig)
        else:
            st.error("Không tìm thấy nghiệm khả thi. Ngân sách quá thấp!")