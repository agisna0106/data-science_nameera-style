
import streamlit as st
import plotly.express as px

from src.database.connection import SessionLocal
from src.analysis.eda import (
    get_transaction_data,
    get_demand_by_attribute,
    get_color_demand,
    get_demand_progress,
    get_demand_summary,
    get_top_products
)

st.set_page_config(
    page_title="Exploratory Data Analysis",
    page_icon="📊",
    layout="wide"
)

st.title("Exploratory Data Analysis")
st.caption(
    "Exploratory analysis of Nameera Style pre-order transactions."
)

st.divider()

db = SessionLocal()

try:

    df = get_transaction_data(db)

    if df.empty:
        st.warning("No transaction data found. Please import a dataset first.")
        st.stop()

    # ==================================
    # 1. DATASET SUMMARY
    # ==================================

    summary = get_demand_summary(df)

    st.subheader("Dataset Overview")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total Items",
        f'{summary["total_items"]:,}'
    )

    col2.metric(
        "Transactions",
        f'{summary["total_transactions"]:,}'
    )

    col3.metric(
        "Unique SKU",
        summary["total_sku"]
    )

    col4.metric(
        "Product Colors",
        summary["total_colors"]
    )

    st.divider()

    # ==================================
    # 2. DEMAND BY COLOR
    # ==================================

    st.subheader("Demand Distribution by Color")

    color_data = get_color_demand(df)

    fig_color = px.bar(
        color_data,
        x="color",
        y="total_pcs",
        text="total_pcs",
        color="color",
        title="Total Demand by Color",
        labels={
            "color": "Product Color",
            "total_pcs": "Demand (pcs)"
        }
    )

    fig_color.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_color,
        use_container_width=True
    )

    st.dataframe(
        color_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ==================================
    # 3. DEMAND BY PRODUCT TYPE
    # ==================================

    st.subheader("Demand by Product Type")

    type_data = get_demand_by_attribute(
        df,
        "product_type"
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_type = px.bar(
            type_data,
            x="product_type",
            y="total_pcs",
            text="total_pcs",
            color="product_type",
            title="Demand by Product Type"
        )

        fig_type.update_layout(
            showlegend=False
        )

        st.plotly_chart(
            fig_type,
            use_container_width=True
        )

    with col2:

        st.dataframe(
            type_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ==================================
    # 4. DEMAND BY AGE GROUP
    # ==================================

    st.subheader("Demand by Age Group")

    age_data = get_demand_by_attribute(
        df,
        "age_group"
    )

    col1, col2 = st.columns(2)

    with col1:

        fig_age = px.pie(
            age_data,
            names="age_group",
            values="total_pcs",
            hole=0.45,
            title="Demand Distribution by Age Group"
        )

        st.plotly_chart(
            fig_age,
            use_container_width=True
        )

    with col2:

        st.dataframe(
            age_data,
            use_container_width=True,
            hide_index=True
        )

    st.divider()

    # ==================================
    # 5. DEMAND BY SIZE
    # ==================================

    st.subheader("Demand by Product Size")

    size_data = get_demand_by_attribute(
        df,
        "size"
    )

    fig_size = px.bar(
        size_data,
        x="size",
        y="total_pcs",
        text="total_pcs",
        color="size",
        title="Demand Distribution by Size"
    )

    fig_size.update_layout(
        showlegend=False
    )

    st.plotly_chart(
        fig_size,
        use_container_width=True
    )

    st.dataframe(
        size_data,
        use_container_width=True,
        hide_index=True
    )

    st.divider()

    # ==================================
    # 6. DEMAND PROGRESS DURING PO
    # ==================================

    st.subheader("Color Demand Progress During PO")

    progress_data = get_demand_progress(df)

    fig_progress = px.line(
        progress_data,
        x="transactions",
        y="total_pcs",
        color="color",
        markers=True,
        title="Cumulative Color Demand",
        labels={
            "transactions": "Accumulated Transactions",
            "total_pcs": "Demand (pcs)",
            "color": "Color"
        }
    )

    st.plotly_chart(
        fig_progress,
        use_container_width=True
    )

    st.dataframe(
        progress_data.pivot(
            index="transactions",
            columns="color",
            values="total_pcs"
        ).fillna(0),
        use_container_width=True
    )

    st.divider()

    # ==================================
    # 7. TOP SKU
    # ==================================

    st.subheader("Top 10 Most Requested SKU")

    top_products = get_top_products(df)

    st.dataframe(
        top_products,
        use_container_width=True,
        hide_index=True
    )

except Exception as e:

    st.error(f"EDA Error: {e}")

finally:
    db.close()
