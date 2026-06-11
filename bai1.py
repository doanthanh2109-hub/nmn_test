import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def run():
    st.header("Bài 1. Hàm sản xuất Cobb-Douglas mở rộng với AI và số hóa")
    
    # Dữ liệu từ Bảng Việt Nam 2020-2025
    data = {
        'Năm': [2020, 2021, 2022, 2023, 2024, 2025],
        'Y': [8044.4, 8487.5, 9513.3, 10221.8, 11511.9, 12847.6],
        'K': [16500, 17800, 19600, 21300, 23500, 25900],
        'L': [53.6, 50.5, 51.7, 52.4, 52.9, 53.4],
        'D': [12.0, 12.7, 14.3, 16.5, 18.3, 19.5],
        'AI': [55.6, 60.2, 65.4, 67.0, 73.8, 80.1],
        'H': [24.1, 26.1, 26.2, 27.0, 28.4, 29.2]
    }
    df = pd.DataFrame(data)
    
    # Đảm bảo dữ liệu luôn được sắp xếp theo trình tự thời gian chuẩn xác
    df = df.sort_values(by='Năm', ascending=True).reset_index(drop=True)
    
    st.subheader("Dữ liệu đầu vào")
    st.dataframe(df, use_container_width=True)
    
    # Tham số độ co giãn
    alpha, beta, gamma, delta, theta = 0.33, 0.42, 0.10, 0.08, 0.07
    
    # Tính TFP (A_t)
    df['TFP (A_t)'] = df['Y'] / (
        (df['K']**alpha) * (df['L']**beta) * (df['D']**gamma) * (df['AI']**delta) * (df['H']**theta)
    )
    
    st.subheader("Kết quả ước lượng Năng suất nhân tố tổng hợp (TFP)")
    st.dataframe(df[['Năm', 'TFP (A_t)']], use_container_width=True)
    
    # Trực quan hóa
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(df['Năm'], df['TFP (A_t)'], marker='o', linewidth=2, color='#1f77b4')
    ax.set_title("Xu hướng TFP của Việt Nam (2020-2025)")
    ax.set_xlabel("Năm")
    ax.set_ylabel("TFP")
    ax.grid(True, linestyle='--', alpha=0.7)
    st.pyplot(fig)