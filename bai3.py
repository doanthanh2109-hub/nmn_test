import streamlit as st
import pandas as pd
import numpy as np


def norm_good(x):
    if x.max() == x.min():
        return pd.Series([1] * len(x), index=x.index)
    return (x - x.min()) / (x.max() - x.min())


def norm_bad(x):
    if x.max() == x.min():
        return pd.Series([1] * len(x), index=x.index)
    return (x.max() - x) / (x.max() - x.min())


def run():
    st.header("Bài 3. TOPSIS - Xếp hạng ưu tiên 10 ngành kinh tế")

    try:
        df = pd.read_csv("data/vietnam_sectors_2024.csv")
    except FileNotFoundError:
        st.error("Không tìm thấy file data/vietnam_sectors_2024.csv")
        return

    st.subheader("1. Dữ liệu đầu vào")
    st.dataframe(df, use_container_width=True)

    st.subheader("2. Điều chỉnh trọng số")

    col1, col2, col3 = st.columns(3)

    with col1:
        w_growth = st.number_input(
            "Tăng trưởng GDP", value=0.15, step=0.01
        )
        w_digital = st.number_input(
            "Chỉ số số hóa", value=0.15, step=0.01
        )
        w_spill = st.number_input(
            "Lan tỏa", value=0.20, step=0.01
        )

    with col2:
        w_export = st.number_input(
            "Xuất khẩu", value=0.15, step=0.01
        )
        w_labor = st.number_input(
            "Việc làm", value=0.10, step=0.01
        )
        w_ai = st.number_input(
            "AI Readiness", value=0.15, step=0.01
        )

    with col3:
        w_rd = st.number_input(
            "R&D Intensity", value=0.10, step=0.01
        )
        w_risk = st.number_input(
            "Rủi ro tự động hóa", value=0.10, step=0.01
        )

    total_w = (
        w_growth
        + w_digital
        + w_spill
        + w_export
        + w_labor
        + w_ai
        + w_rd
        + w_risk
    )

    st.info(f"Tổng trọng số hiện tại: {total_w:.2f}")

    if abs(total_w - 1.0) > 0.001:
        st.warning("Khuyến nghị tổng trọng số bằng 1.0")

    if st.button("Tính Priority Score"):

        cols_good = [
            "growth_rate_2024_pct",
            "digital_index_0_100",
            "spillover_coef_0_1",
            "export_billion_USD",
            "labor_million",
            "ai_readiness_0_100",
            "rd_intensity_pct",
        ]

        col_bad = "automation_risk_pct"

        missing_cols = [
            c for c in cols_good + [col_bad]
            if c not in df.columns
        ]

        if missing_cols:
            st.error(f"Thiếu cột dữ liệu: {missing_cols}")
            st.write("Các cột hiện có:")
            st.write(df.columns.tolist())
            return

        Xg = df[cols_good].apply(norm_good)
        Xb = norm_bad(df[col_bad])

        weights = np.array([
            w_growth,
            w_digital,
            w_spill,
            w_export,
            w_labor,
            w_ai,
            w_rd,
        ])

        priority = Xg.dot(weights) + w_risk * Xb

        result = df.copy()
        result["Priority_Score"] = priority

        result = result.sort_values(
            by="Priority_Score",
            ascending=False
        ).reset_index(drop=True)

        result.index += 1

        st.subheader("3. Bảng xếp hạng")

        st.dataframe(
            result[
                [
                    "sector_name_vi",
                    "Priority_Score",
                ]
            ],
            use_container_width=True,
        )

        st.subheader("4. Top ngành ưu tiên")

        st.bar_chart(
            result.set_index("sector_name_vi")[
                "Priority_Score"
            ]
        )