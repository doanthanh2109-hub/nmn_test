import streamlit as st
import pulp
import pandas as pd

def run():
    st.header("Bài 5. Quy hoạch nguyên hỗn hợp (MIP) lựa chọn dự án chuyển đổi số")
    
    # Cho phép nhập liệu thủ công các tham số quản lý thay vì fix cứng
    st.subheader("1. Điều chỉnh tham số ngân sách & Ràng buộc")
    col1, col2 = st.columns(2)
    with col1:
        total_budget = st.number_input("Tổng ngân sách 5 năm (tỷ VND):", min_value=10000, value=80000, step=5000)
        budget_y1_y2 = st.number_input("Trần ngân sách năm 1-2 (tỷ VND):", min_value=10000, value=40000, step=5000)
    with col2:
        require_p1_p2 = st.checkbox("Bắt buộc chọn cả P1 và P2 (Theo yêu cầu Quốc hội)", value=False)
        require_p14 = st.checkbox("Bắt buộc có An ninh mạng (P14)", value=True)
        
    if st.button("Chạy mô hình MIP lựa chọn dự án"):
        P = list(range(1, 16))
        
        # Dữ liệu 15 dự án (Chi phí, Chi phí năm 1-2, Lợi ích NPV)
        C = {1:12000, 2:11500, 3:18000, 4:4500, 5:3200, 6:5800, 7:6500, 8:15000, 9:2500, 10:7200, 11:4800, 12:8500, 13:20000, 14:3800, 15:1500}
        C1 = {1:8500, 2:7500, 3:12000, 4:3500, 5:2500, 6:4000, 7:4500, 8:9000, 9:1800, 10:5000, 11:3500, 12:5500, 13:13000, 14:2800, 15:1200}
        B = {1:21500, 2:20800, 3:32500, 4:9200, 5:6800, 6:11400, 7:12200, 8:28500, 9:5800, 10:13800, 11:8500, 12:16200, 13:35000, 14:7500, 15:3800}
        
        # Khởi tạo mô hình
        m = pulp.LpProblem('VN_Project_Selection', pulp.LpMaximize)
        y = pulp.LpVariable.dicts('y', P, cat='Binary')
        
        # Hàm mục tiêu
        m += pulp.lpSum(B[i] * y[i] for i in P), "Total_Benefit"
        
        # Ràng buộc cơ bản
        m += pulp.lpSum(C[i] * y[i] for i in P) <= total_budget, "C1_Total_Budget"
        m += pulp.lpSum(C1[i] * y[i] for i in P) <= budget_y1_y2, "C2_Budget_Y1_Y2"
        
        # Ràng buộc logic
        if not require_p1_p2:
            m += y[1] + y[2] <= 1, "C3_Mutually_Exclusive_Datacenter"
        else:
            m += y[1] == 1
            m += y[2] == 1
            
        m += y[8] <= y[12], "C4_AI_needs_Engineers"
        m += y[13] <= y[12], "C5_Semiconductor_needs_Engineers"
        m += y[4] + y[5] >= 1, "C6_At_least_one_Gov_project"
        
        if require_p14:
            m += y[14] >= 1, "C6_Mandatory_Security"
            
        m += pulp.lpSum(y[i] for i in P) >= 7, "C7_Min_Projects"
        m += pulp.lpSum(y[i] for i in P) <= 11, "C7_Max_Projects"
        
        # Giải bài toán
        m.solve(pulp.PULP_CBC_CMD(msg=False))
        
        # Hiển thị
        if pulp.LpStatus[m.status] == 'Optimal':
            st.success(f"Tìm thấy danh mục tối ưu! Tổng lợi ích NPV: **{pulp.value(m.objective):,.0f} tỷ VND**")
            
            selected = []
            total_cost = 0
            for i in P:
                if y[i].varValue is not None and y[i].varValue > 0.5:
                    selected.append({"Mã DA": f"P{i}", "Chi phí": C[i], "Lợi ích": B[i]})
                    total_cost += C[i]
            
            st.write(f"**Tổng chi phí sử dụng:** {total_cost:,.0f} tỷ VND")
            st.table(pd.DataFrame(selected))
        else:
            st.error("Bài toán vô nghiệm. Khả năng cao do vi phạm ràng buộc ngân sách hoặc bắt buộc chọn quá nhiều dự án.")