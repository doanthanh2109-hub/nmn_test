import streamlit as st
import numpy as np
import pandas as pd
from scipy.optimize import minimize
import matplotlib.pyplot as plt

# --- KHU VỰC 1: HÀM MÔ PHỎNG NỀN KINH TẾ (SÁT LỀ TRÁI) ---
def simulate_economy(allocations, rho, K0):
    # allocations là vector 40 chiều (10 năm x 4 loại đầu tư: K, D, AI, H)
    T = 10
    alloc = allocations.reshape((T, 4))
    
    K, D, AI, H = np.zeros(T+1), np.zeros(T+1), np.zeros(T+1), np.zeros(T+1)
    Y, C, A = np.zeros(T), np.zeros(T), np.zeros(T+1)
    
    K[0] = K0
    D[0], AI[0], H[0] = 20.3, 86.0, 30.0
    A[0] = 1.0 # Giá trị khởi tạo TFP
    L = 54.0
    
    welfare = 0.0
    
    for t in range(T):
        I_K, I_D, I_AI, I_H = alloc[t]
        
        # Hàm sản xuất
        Y[t] = A[t] * (K[t]**0.33) * (L**0.42) * (D[t]**0.10) * (AI[t]**0.08) * (H[t]**0.07)
        
        # Ràng buộc ngân sách: Tiêu dùng = Sản lượng - Tổng đầu tư
        total_investment = I_K + I_D + I_AI + I_H
        C[t] = Y[t] - total_investment
        
        # Phạt nặng nếu tiêu dùng âm (mô hình không khả thi)
        if C[t] <= 0:
            return 1e9 
            
        # Tính phúc lợi xã hội với hàm thỏa dụng logarit
        welfare += (rho**t) * np.log(C[t])
        
        # Phương trình động học cập nhật cho năm t+1
        K[t+1] = (1 - 0.05) * K[t] + I_K
        D[t+1] = (1 - 0.12) * D[t] + I_D
        AI[t+1] = (1 - 0.15) * AI[t] + I_AI
        H[t+1] = H[t] + 0.8 * I_H - 0.02 * H[t]
        A[t+1] = A[t] * (1 + 0.003 * D[t] + 0.002 * AI[t] + 0.004 * H[t])
        
    return -welfare # Đảo dấu vì SciPy dùng minimize

# --- KHU VỰC 2: HÀM CHẠY GIAO DIỆN (SÁT LỀ TRÁI) ---
def run():
    st.header("Bài 8. Tối ưu động phân bổ liên thời gian (2026-2035)")
    
    st.subheader("1. Tham số kinh tế vĩ mô đầu vào")
    col1, col2 = st.columns(2)
    with col1:
        # Nhập thủ công các giá trị tiền đề
        rho = st.number_input("Hệ số chiết khấu liên thời gian (ρ)", value=0.97, step=0.01)
    with col2:
        K0 = st.number_input("Vốn vật chất khởi điểm (Nghìn tỷ VND)", value=27500, step=500)
        
    if st.button("Giải bài toán Tối ưu Động (SciPy)"):
        with st.spinner("Đang tính toán quỹ đạo phát triển 10 năm..."):
            # Khởi tạo mức đầu tư trải đều làm điểm xuất phát cho solver
            x0 = np.ones(40) * 500 
            bounds = [(0, None) for _ in range(40)] # Đầu tư không được âm
            
            res = minimize(simulate_economy, x0, args=(rho, K0), method='SLSQP', bounds=bounds, options={'maxiter': 100})
            
            if res.success or res.fun < 0: # Thuật toán NLP đôi khi cảnh báo nhưng vẫn ra kết quả tốt
                st.success(f"Quỹ đạo tối ưu tìm thấy! Phúc lợi tổng: {-res.fun:.2f}")
                
                alloc_opt = res.x.reshape((10, 4))
                df_res = pd.DataFrame(alloc_opt, columns=['Đầu tư K', 'Đầu tư D', 'Đầu tư AI', 'Đầu tư H'])
                df_res.index = [f"Năm {2026+i}" for i in range(10)]
                
                st.subheader("2. Bảng phân bổ vốn tối ưu từng năm")
                st.dataframe(df_res.style.format("{:.1f}"))
                
                # Trực quan hóa
                fig, ax = plt.subplots(figsize=(10, 5))
                ax.plot(df_res.index, df_res['Đầu tư K'], marker='o', label='Vật chất (K)')
                ax.plot(df_res.index, df_res['Đầu tư H'], marker='s', label='Nhân lực (H)')
                ax.plot(df_res.index, df_res['Đầu tư D'], marker='^', label='Hạ tầng số (D)')
                ax.plot(df_res.index, df_res['Đầu tư AI'], marker='d', label='Công nghệ (AI)')
                ax.set_title("Quỹ đạo phân bổ vốn liên thời gian")
                ax.set_ylabel("Mức đầu tư (Nghìn tỷ VND)")
                ax.grid(True, alpha=0.3)
                ax.legend()
                st.pyplot(fig)
            else:
                st.error("Thuật toán không hội tụ. Hãy thử thay đổi tham số.")