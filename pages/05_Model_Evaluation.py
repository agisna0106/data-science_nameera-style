
import streamlit as st
import pandas as pd
import plotly.express as px

from src.database.connection import SessionLocal
from src.database.models import (
    ImportBatch,
    AnalysisRun,
    ModelMetric,
)


st.set_page_config(
    page_title="Model Evaluation",
    page_icon="📊",
    layout="wide",
)

st.title("Model Evaluation")
st.caption(
    "Evaluasi model klasifikasi prioritas persediaan Nameera Style"
)

db = SessionLocal()

try:
    batches = (
        db.query(ImportBatch)
        .order_by(ImportBatch.imported_at.desc())
        .all()
    )

    if not batches:
        st.warning("Belum ada dataset.")
        st.stop()

    selected_batch = st.selectbox(
        "Pilih Import Batch",
        batches,
        format_func=lambda x: (
            f"Batch {x.id} - {x.file_name}"
        ),
    )

    label_rule = st.selectbox(
        "Aturan Label",
        ["median_8", "top_19"],
        format_func=lambda x: {
            "median_8": "Median (>= 8 pcs)",
            "top_19": "19 SKU Teratas",
        }[x],
    )

    runs = (
        db.query(AnalysisRun)
        .filter(
            AnalysisRun.batch_id == selected_batch.id,
            AnalysisRun.label_rule == label_rule,
        )
        .order_by(AnalysisRun.cutoff)
        .all()
    )

    if not runs:
        st.warning("Hasil eksperimen belum ditemukan.")
        st.stop()

    selected_cutoff = st.selectbox(
        "Titik Potong Transaksi",
        [run.cutoff for run in runs],
    )

    selected_run = next(
        run for run in runs
        if run.cutoff == selected_cutoff
    )

    metrics = (
        db.query(ModelMetric)
        .filter(
            ModelMetric.analysis_id == selected_run.id
        )
        .all()
    )

    if not metrics:
        st.warning("Metrik belum tersimpan.")
        st.stop()

    result_df = pd.DataFrame([
        {
            "Model": item.model_name,
            "Accuracy": item.accuracy,
            "Precision": item.precision,
            "Recall": item.recall,
            "F1-score": item.f1_score,
        }
        for item in metrics
    ])

    st.subheader("Ringkasan Evaluasi")

    best_model = result_df.loc[
        result_df["F1-score"].idxmax()
    ]

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Model dengan F1 Tertinggi",
        best_model["Model"],
    )

    col2.metric(
        "F1-score",
        f"{best_model['F1-score']:.4f}",
    )

    col3.metric(
        "Recall",
        f"{best_model['Recall']:.4f}",
    )

    st.divider()

    st.subheader("Perbandingan Metrik Model")

    st.dataframe(
        result_df.style.format({
            "Accuracy": "{:.4f}",
            "Precision": "{:.4f}",
            "Recall": "{:.4f}",
            "F1-score": "{:.4f}",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.subheader("Perbandingan F1-score")

    fig = px.bar(
        result_df.sort_values(
            "F1-score",
            ascending=False,
        ),
        x="Model",
        y="F1-score",
        text_auto=".4f",
        color="Model",
        title=f"F1-score pada {selected_cutoff} Transaksi",
    )

    fig.update_layout(
        yaxis_range=[0, 1],
        showlegend=False,
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.subheader("Perbandingan Precision, Recall, dan F1")

    comparison = result_df.melt(
        id_vars="Model",
        value_vars=[
            "Precision",
            "Recall",
            "F1-score",
        ],
        var_name="Metric",
        value_name="Score",
    )

    fig2 = px.bar(
        comparison,
        x="Model",
        y="Score",
        color="Metric",
        barmode="group",
        title="Model Performance Comparison",
    )

    fig2.update_layout(yaxis_range=[0, 1])

    st.plotly_chart(
        fig2,
        use_container_width=True,
    )

    st.download_button(
        "Download Evaluation CSV",
        result_df.to_csv(index=False),
        file_name=(
            f"evaluation_{label_rule}_{selected_cutoff}.csv"
        ),
        mime="text/csv",
    )

finally:
    db.close()
