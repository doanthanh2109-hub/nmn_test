import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import plotly.express as px
from pymoo.core.problem import ElementwiseProblem
from pymoo.algorithms.moo.nsga2 import NSGA2
from pymoo.optimize import minimize

# --- KHU VỰC 1: ĐỊNH NGHĨA CLASS BÀI TOÁN ---
class VietnamDigitalProblem(ElementwiseProblem):
    def __init__(self):
        super().__init__(n_var=24, n_obj=4, n_ieq_constr=2, xl=np.zeros(24), xu=np.ones(24)*12000)
        # Ma trận hệ số beta (6 vùng x 4 hạng mục)
        self.beta = np.array([
            [1.15, 0.85, 0.55, 1.30],
            [0.95, 1.25, 1.40, 1.05],
            [1.05, 0.95, 0.85, 1.15],
            [1.20, 0.75, 0.45, 1.35],
            [0.90, 1.30, 1.55, 1.00],
            [1.10, 0.85, 0.65, 1.25]
        ])
        self.e = np.array([0.42, 0.55, 0.48, 0.32, 0.62, 0.38])
        self.rho = np.array([0.18, 0.45, 0.28, 0.12, 0.52, 0.22])
        self.sig = np.array([0.32, 0.28, 0.30, 0.35, 0.25, 0.30])

    def _evaluate(self, x, out, *args, **kwargs):
        X = x.reshape((6, 4))
        
        # Hàm mục tiêu (pymoo mặc định minimize, nên GDP phải đảo dấu)
        f1 = -np.sum(self.beta * X)
        sums = X.sum(axis=1)
        f2 = np.mean(np.abs(sums - sums.mean())) # Xấp xỉ Gini
        f3 = np.sum(self.e * (X[:, 0] + X[:, 2]))
        f4 = np.sum(self.rho * X[:, 2]) - np.sum(self.sig * X[:, 3])
        
        out["F"] = [f1, f2, f3, f4]
        
        # Ràng buộc ngân sách
        g1 = np.sum(X) - 50000
        g2 = 12000 - np.sum(X[:, 3]) # Sàn nhân lực
        out["G"] = [g1, g2]

# --- KHU VỰC 2: HÀM CHẠY GIAO DIỆN (BẮT BUỘC SÁT LỀ TRÁI) ---
def run():
    st.header("Bài 7. Tối ưu đa mục tiêu Pareto với NSGA-II")
    
    st.subheader("1. Điều chỉnh trọng số thỏa hiệp (Thủ công)")
    st.write("Nhập trọng số ưu tiên chính sách để chọn ra phương án tốt nhất từ tập Pareto:")
    
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        w_gdp = st.number_input("Tăng trưởng", value=0.40, step=0.05)
    with col2:
        w_gini = st.number_input("Bao trùm", value=0.25, step=0.05)
    with col3:
        w_env = st.number_input("Môi trường", value=0.20, step=0.05)
    with col4:
        w_risk = st.number_input("An ninh số", value=0.15, step=0.05)

    if st.button("Chạy thuật toán NSGA-II"):
        with st.spinner('Đang chạy thuật toán tiến hóa (có thể mất 10-15 giây)...'):
            problem = VietnamDigitalProblem()
            algorithm = NSGA2(pop_size=50) # Đặt pop_size=50 để web chạy nhanh
            res = minimize(problem, algorithm, ('n_gen', 100), seed=42, verbose=False)
            
            if res.F is not None:
                st.success("Đã tìm ra tập nghiệm Pareto!")
                
                # Trích xuất kết quả (đảo dấu lại f1 để hiển thị GDP thực)
                df_res = pd.DataFrame(res.F, columns=['GDP Gain', 'Gini', 'Emission', 'Cyber Risk'])
                df_res['GDP Gain'] = -df_res['GDP Gain']
                
                # Vẽ biểu đồ phân tán 3D bằng Plotly
                fig = px.scatter_3d(df_res, x='GDP Gain', y='Gini', z='Emission', color='Cyber Risk',
                                    title="Đường biên Pareto 3D", opacity=0.7)
                st.plotly_chart(fig, use_container_width=True)
                
                # Trích xuất nghiệm tốt nhất bằng trọng số nhập thủ công
                weights = np.array([w_gdp, w_gini, w_env, w_risk])
                norm_F = (res.F - res.F.min(axis=0)) / (res.F.max(axis=0) - res.F.min(axis=0))
                
                # Điểm thỏa hiệp (TOPSIS đơn giản hóa)
                scores = np.sum(norm_F * weights, axis=1)
                best_idx = np.argmin(scores)
                
                st.subheader("2. Nghiệm thỏa hiệp tối ưu nhất")
                best_solution = df_res.iloc[[best_idx]]
                st.dataframe(best_solution.style.format("{:.2f}"))
            else:
                st.error("Không tìm thấy nghiệm khả thi. Hãy kiểm tra lại ràng buộc.")