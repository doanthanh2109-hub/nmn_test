import streamlit as st

# Import toàn bộ 12 module bài tập đã hoàn thiện
from src import bai1, bai2, bai3, bai4, bai5, bai6, bai7, bai8, bai9, bai10, bai11, bai12

# 1. CẤU HÌNH TRANG WEB (Bắt buộc phải đặt ở dòng đầu tiên)
st.set_page_config(
    page_title="AIDEOM-VN Dashboard",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. CHÈN CSS TÙY CHỈNH (Trang trí giao diện)
st.markdown("""
    <style>
    /* Chỉnh màu và phông chữ cho tiêu đề chính */
    .main-title {
        font-size: 2.8rem;
        color: #1E3A8A;
        font-weight: 800;
        text-align: center;
        margin-bottom: 10px;
    }
    /* Chỉnh màu cho tiêu đề phụ */
    .sub-title {
        font-size: 1.2rem;
        color: #4B5563;
        text-align: center;
        margin-bottom: 30px;
        font-style: italic;
    }
    /* Ẩn bớt menu mặc định của Streamlit cho chuyên nghiệp */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    </style>
""", unsafe_allow_html=True)

# 3. THIẾT KẾ THANH ĐIỀU HƯỚNG BÊN TRÁI (SIDEBAR)
# Thêm ảnh minh họa nhỏ trên cùng của sidebar
st.sidebar.image("https://images.unsplash.com/photo-1551288049-bebda4e38f71?auto=format&fit=crop&w=800&q=80", use_container_width=True)

st.sidebar.title("AIDEOM-VN 🇻🇳")
st.sidebar.caption("Hệ thống Hỗ trợ Ra Quyết định Kinh tế")
st.sidebar.markdown("---")

# Danh sách menu có kèm Emoji trực quan
menu_options = [
    "🏠 Trang chủ",
    "📈 Bài 1: Hàm Cobb-Douglas",
    "💰 Bài 2: LP Phân bổ ngân sách",
    "📊 Bài 3: TOPSIS 10 ngành",
    "🗺️ Bài 4: LP Phân bổ ngành - vùng",
    "🎯 Bài 5: MIP Chọn dự án CĐS",
    "🏆 Bài 6: TOPSIS 6 vùng AI",
    "⚖️ Bài 7: Đa mục tiêu NSGA-II",
    "⏳ Bài 8: Tối ưu động 2026-2035",
    "👥 Bài 9: Mô phỏng lao động",
    "🎲 Bài 10: Quy hoạch ngẫu nhiên",
    "🤖 Bài 11: RL Q-learning",
    "🚀 Bài 12: Đồ án tích hợp"
]

selection = st.sidebar.radio("📌 CHỌN MODULE BÀI TẬP:", menu_options)

st.sidebar.markdown("---")
st.sidebar.info("Phát triển dựa trên dữ liệu vĩ mô 2020-2025.")

# 4. LOGIC ĐIỀU HƯỚNG & HIỂN THỊ NỘI DUNG
if selection == "🏠 Trang chủ":
    # Giao diện Trang chủ sinh động
    st.markdown('<p class="main-title">MÔ HÌNH RA QUYẾT ĐỊNH PHÁT TRIỂN KINH TẾ</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-title">Tối ưu hóa nguồn lực số Việt Nam trong kỷ nguyên Trí tuệ nhân tạo (AI)</p>', unsafe_allow_html=True)
    
    # Banner chính của trang web
    st.image("https://images.unsplash.com/photo-1460925895917-afdab827c52f?auto=format&fit=crop&w=1200&q=80", use_container_width=True)
    
    st.markdown("### 📊 Tổng quan Chỉ số Vĩ mô (Tham chiếu Năm 2024)")
    
    # 4 Cột KPI hiển thị số liệu nổi bật
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="GDP Việt Nam", value="11.512 Nghìn Tỷ", delta="+7.09%")
    with col2:
        st.metric(label="Tỷ trọng Kinh tế số", value="18.3%", delta="+1.8%")
    with col3:
        st.metric(label="FDI Giải ngân", value="25.35 Tỷ USD", delta="+2.1 Tỷ USD")
    with col4:
        st.metric(label="Chỉ số GII toàn cầu", value="Hạng 44", delta="Giữ vững")

    st.markdown("---")
    st.success("""
    **Chào mừng bạn đến với Hệ thống AIDEOM-VN!**
    
    * Hãy sử dụng thanh điều hướng bên trái để khám phá 12 module tối ưu hóa.
    * Hệ thống bao gồm các mô hình từ cơ bản (Cobb-Douglas, TOPSIS, Quy hoạch tuyến tính) đến nâng cao (Đa mục tiêu NSGA-II, Tối ưu động, Q-Learning).
    * Đặc biệt: Module **Bài 12** cung cấp bảng điều khiển trung tâm (Dashboard) so sánh trực quan 5 kịch bản chính sách chiến lược.
    """)

# Kết nối gọi hàm run() của các file bài tập tương ứng
elif selection == "📈 Bài 1: Hàm Cobb-Douglas":
    bai1.run()

elif selection == "💰 Bài 2: LP Phân bổ ngân sách":
    bai2.run()

elif selection == "📊 Bài 3: TOPSIS 10 ngành":
    bai3.run()

elif selection == "🗺️ Bài 4: LP Phân bổ ngành - vùng":
    bai4.run()

elif selection == "🎯 Bài 5: MIP Chọn dự án CĐS":
    bai5.run()

elif selection == "🏆 Bài 6: TOPSIS 6 vùng AI":
    bai6.run()

elif selection == "⚖️ Bài 7: Đa mục tiêu NSGA-II":
    bai7.run()

elif selection == "⏳ Bài 8: Tối ưu động 2026-2035":
    bai8.run()

elif selection == "👥 Bài 9: Mô phỏng lao động":
    bai9.run()

elif selection == "🎲 Bài 10: Quy hoạch ngẫu nhiên":
    bai10.run()

elif selection == "🤖 Bài 11: RL Q-learning":
    bai11.run()

elif selection == "🚀 Bài 12: Đồ án tích hợp":
    bai12.run()

else:
    st.error("Lỗi điều hướng. Vui lòng chọn lại module.")