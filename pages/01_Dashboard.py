
import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

from src.database.connection import SessionLocal
from src.database.models import (
    ImportBatch,
    Order,
    OrderItem,
    Product,
)

# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Research Dashboard | Nameera Style",
    page_icon="📊",
    layout="wide",
)

st.title("Research Dashboard")
st.caption(
    "Analisis Data Permintaan untuk Klasifikasi Prioritas "
    "Persediaan Warna Pakaian Menggunakan Random Forest Classifier"
)

# --------------------------------------------------
# DATABASE
# --------------------------------------------------

db = SessionLocal()

try:
    latest_batch = (
        db.query(ImportBatch)
        .order_by(ImportBatch.id.desc())
        .first()
    )

    if latest_batch is None:
        st.warning("Belum ada dataset yang diimpor.")
        st.stop()

    batch_id = latest_batch.id

    total_transactions = (
        db.query(Order)
        .filter(Order.batch_id == batch_id)
        .count()
    )

    total_items = (
        db.query(OrderItem)
        .join(Order, OrderItem.order_id == Order.id)
        .filter(Order.batch_id == batch_id)
        .with_entities(OrderItem.quantity)
        .all()
    )

    total_quantity = sum(
        row[0] for row in total_items
    )

    total_products = db.query(Product).count()

    # Retrieve product demand
    product_data = (
        db.query(
            Product.color,
            OrderItem.quantity,
        )
        .join(OrderItem, OrderItem.product_id == Product.id)
        .join(Order, Order.id == OrderItem.order_id)
        .filter(Order.batch_id == batch_id)
        .all()
    )

    demand_df = pd.DataFrame(
        product_data,
        columns=["color", "quantity"]
    )

finally:
    db.close()

# --------------------------------------------------
# KPI SECTION
# --------------------------------------------------

st.subheader("Dataset Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total Transactions",
    f"{total_transactions:,}"
)

col2.metric(
    "Total Items Sold",
    f"{total_quantity:,}"
)

col3.metric(
    "Unique SKUs",
    f"{total_products:,}"
)

col4.metric(
    "Product Colors",
    demand_df["color"].nunique()
)

st.divider()

# --------------------------------------------------
# COLOR DEMAND
# --------------------------------------------------

st.subheader("Demand Distribution by Color")

color_demand = (
    demand_df.groupby("color")["quantity"]
    .sum()
    .reset_index()
    .sort_values("quantity", ascending=False)
)

col_chart, col_table = st.columns(
    [2, 1]
)

with col_chart:
    fig = px.bar(
        color_demand,
        x="color",
        y="quantity",
        color="color",
        text="quantity",
        title="Total Demand per Color",
        labels={
            "color": "Product Color",
            "quantity": "Total Quantity",
        },
    )

    fig.update_layout(
        showlegend=False,
        xaxis_title="Color",
        yaxis_title="Quantity Sold",
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )

with col_table:
    st.markdown("**Color Demand Summary**")
    st.dataframe(
        color_demand,
        hide_index=True,
        use_container_width=True
    )

st.divider()

# --------------------------------------------------
# MODEL PERFORMANCE
# --------------------------------------------------

st.subheader("Machine Learning Performance")

results_dir = Path("artifacts/results")

label_rule = st.selectbox(
    "Select Labeling Method",
    options=["median_8", "top_19"],
    format_func=lambda x: (
        "Median Threshold (8 pcs)"
        if x == "median_8"
        else "Top 19 SKU"
    ),
)

cutoff = st.selectbox(
    "Select Transaction Cutoff",
    options=[130, 174, 217, 260],
    index=1,
)

summary_file = (
    results_dir / f"{label_rule}_summary.csv"
)

if summary_file.exists():

    model_df = pd.read_csv(summary_file)

    model_df = model_df[
        model_df["cutoff"] == cutoff
    ].copy()

    if not model_df.empty:

        # Adapt column names to the generated summary
        if "f1_mean" in model_df.columns:
            f1_column = "f1_mean"
        elif "f1_score_mean" in model_df.columns:
            f1_column = "f1_score_mean"
        else:
            f1_column = None

        if f1_column:
            model_df = model_df.sort_values(
                f1_column,
                ascending=False
            )

            fig_model = px.bar(
                model_df,
                x="model_name",
                y=f1_column,
                text_auto=".3f",
                title="Model Comparison — F1 Score",
                labels={
                    "model_name": "Model",
                    f1_column: "F1 Score",
                },
            )

            st.plotly_chart(
                fig_model,
                use_container_width=True
            )

            best_model = model_df.iloc[0]

            st.success(
                f"Highest F1 Score: "
                f"{best_model['model_name']} "
                f"({best_model[f1_column]:.4f})"
            )
        else:
            st.warning(
                "Kolom F1 pada file summary belum dikenali. "
                "Periksa struktur CSV."
            )
    else:
        st.info("Tidak ada hasil untuk cutoff tersebut.")
else:
    st.warning("File hasil evaluasi belum ditemukan.")

st.divider()

# --------------------------------------------------
# RESEARCH INFORMATION
# --------------------------------------------------

st.subheader("Research Information")

st.markdown("""
**Research Objective**

Mengklasifikasikan prioritas permintaan persediaan produk
berdasarkan kombinasi jenis produk, kelompok usia, ukuran,
dan warna menggunakan pendekatan machine learning.

**Research Workflow**

1. Data collection and import
2. Data cleaning and transformation
3. Exploratory Data Analysis
4. Feature engineering and labeling
5. Model training and evaluation
6. Model interpretation
""")

st.info(
    "Catatan penelitian: Analisis menggunakan satu periode "
    "Purchase Order. Urutan transaksi digunakan sebagai "
    "pendekatan urutan waktu karena tanggal transaksi tidak tersedia. "
    "Hasil model bersifat eksperimental dan belum dapat dianggap "
    "sebagai sistem prediksi operasional."
)
