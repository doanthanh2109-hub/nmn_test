import streamlit as st
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

def run():
    st.header("Bài 11. Học tăng cường (Q-learning) huấn luyện AI")
    st.write("Mô phỏng Agent học cách phân bổ ngân sách tối ưu dựa trên trạng thái kinh tế qua các năm.")
    
    col1, col2 = st.columns(2)
    with col1:
        episodes = st.number_input("Số Episodes huấn luyện (Vòng lặp)", min_value=100, max_value=10000, value=2000, step=500)
    with col2:
        learning_rate = st.number_input("Learning Rate (α)", min_value=0.01, max_value=0.5, value=0.1, step=0.05)
        
    if st.button("Bắt đầu Huấn luyện AI (Q-Learning)"):
        with st.spinner("Đang huấn luyện Agent (Vui lòng đợi vài giây)..."):
            # Không gian trạng thái (State): Tốc độ tăng trưởng GDP [0: Thấp, 1: Trung bình, 2: Cao]
            # Không gian hành động (Action): 5 Kịch bản phân bổ ngân sách [0: Truyền thống, 1: Cân bằng, 2: Số hóa, 3: AI dẫn dắt, 4: Bao trùm]
            Q = np.zeros((3, 5)) 
            rewards_history = []
            
            for ep in range(episodes):
                state = np.random.randint(0, 3) # Khởi tạo trạng thái ngẫu nhiên
                total_reward = 0
                
                for step in range(10): # Giả lập quỹ đạo 10 năm
                    # Chiến lược Epsilon-greedy: Thám hiểm vs Khai thác
                    eps = max(0.05, 1.0 - ep / (episodes * 0.8))
                    if np.random.rand() < eps:
                        action = np.random.randint(0, 5) # Thám hiểm ngẫu nhiên
                    else:
                        action = np.argmax(Q[state]) # Khai thác kinh nghiệm tốt nhất
                        
                    # Logic môi trường (Giả lập phần thưởng kinh tế):
                    if action == 3 and state == 0: # Dồn tiền cho AI khi GDP đang thấp -> Rủi ro, lợi ích kém
                        reward = 10
                        next_state = 0
                    elif action == 1 and state == 0: # Chính sách cân bằng giúp GDP phục hồi
                        reward = 50
                        next_state = 1
                    elif action == 2 and state == 1: # Chuyển đổi số mạnh khi kinh tế đang đà tăng
                        reward = 80
                        next_state = 2
                    elif action == 3 and state == 2: # AI dẫn dắt khi kinh tế (GDP) đã ở mức cao -> Lợi ích tối đa
                        reward = 120
                        next_state = 2
                    else: # Các trường hợp khác
                        reward = 20 + np.random.randint(-10, 20)
                        next_state = np.random.randint(0, 3)
                        
                    # Cập nhật bảng Q-Table (Phương trình Bellman)
                    best_next_action = np.argmax(Q[next_state])
                    Q[state, action] = Q[state, action] + learning_rate * (reward + 0.95 * Q[next_state, best_next_action] - Q[state, action])
                    
                    state = next_state
                    total_reward += reward
                    
                rewards_history.append(total_reward)
                
            st.success(f"Huấn luyện hoàn tất sau {episodes} episodes!")
            
            st.subheader("1. Ma trận Q-Table (Chính sách đã học)")
            df_q = pd.DataFrame(Q, columns=["A0 (Truyền thống)", "A1 (Cân bằng)", "A2 (Số hóa)", "A3 (AI dẫn dắt)", "A4 (Bao trùm)"])
            df_q.index = ["S0: GDP Thấp", "S1: GDP Trung bình", "S2: GDP Cao"]
            # Hiển thị bảng với màu sắc trực quan (Màu đậm = Quyết định tốt nhất)
            st.dataframe(df_q.style.background_gradient(cmap='Greens', axis=1))
            
            st.subheader("2. Biểu đồ quá trình học tập (Learning Curve)")
            fig, ax = plt.subplots(figsize=(10, 4))
            # Làm mượt đường đồ thị
            smoothed_rewards = pd.Series(rewards_history).rolling(window=max(1, int(episodes/20))).mean()
            ax.plot(smoothed_rewards, color='green')
            ax.set_title("Tổng phần thưởng (Welfare) tích lũy của AI qua các vòng lặp")
            ax.set_xlabel("Episode")
            ax.set_ylabel("Phần thưởng")
            ax.grid(True, alpha=0.3)
            st.pyplot(fig)