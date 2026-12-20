
from pathlib import Path

import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
    page_title="Model Interpretation",
    page_icon="🔍",
    layout="wide",
)

st.title("Model Interpretation")
st.caption(
    "Analisis kesalahan prediksi dan kontribusi fitur Random Forest"
)

RESULT_DIR = Path("artifacts/results")

label_rule = st.selectbox(
    "Aturan Label",
    ["median_8", "top_19"],
    format_func=lambda x: {
        "median_8": "Median (>= 8 pcs)",
        "top_19": "19 SKU Teratas",
    }[x],
)

confusion_path = (
    RESULT_DIR / f"{label_rule}_confusion.csv"
)

importance_path = (
    RESULT_DIR / f"{label_rule}_feature_importance_174.csv"
)

if not confusion_path.exists() or not importance_path.exists():
    st.warning(
        "File interpretasi belum tersedia. "
        "Jalankan run_interpretation.py terlebih dahulu."
    )
    st.stop()

confusion_df = pd.read_csv(confusion_path)
importance_df = pd.read_csv(importance_path)

st.subheader("Confusion Matrix")

cutoff = st.selectbox(
    "Titik Potong Transaksi",
    sorted(confusion_df["cutoff"].unique()),
)

model_name = st.selectbox(
    "Model",
    sorted(confusion_df["model_name"].unique()),
)

selected = confusion_df[
    (confusion_df["cutoff"] == cutoff)
    & (confusion_df["model_name"] == model_name)
]

if not selected.empty:

    row = selected.iloc[0]

    tn = int(row["TN"])
    fp = int(row["FP"])
    fn = int(row["FN"])
    tp = int(row["TP"])

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("True Negative", tn)
    col2.metric("False Positive", fp)
    col3.metric("False Negative", fn)
    col4.metric("True Positive", tp)

    matrix = pd.DataFrame(
        [
            [tn, fp],
            [fn, tp],
        ],
        index=["Actual Low", "Actual High"],
        columns=["Predicted Low", "Predicted High"],
    )

    fig = px.imshow(
        matrix,
        text_auto=True,
        color_continuous_scale="Blues",
        aspect="auto",
        title=f"{model_name} - {cutoff} Transactions",
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
    )

    st.info(
        f"Total prediksi out-of-fold: "
        f"{int(row['total_predictions'])}. "
        "Angka ini mengakumulasi 20 pengulangan validasi silang."
    )

st.divider()

st.subheader("Random Forest Feature Importance")

st.caption(
    "Analisis deskriptif pada 174 transaksi pertama. "
    "Nilai menunjukkan impurity-based feature importance."
)

top_n = st.slider(
    "Jumlah fitur yang ditampilkan",
    min_value=5,
    max_value=min(20, len(importance_df)),
    value=min(10, len(importance_df)),
)

top_features = importance_df.head(top_n).sort_values(
    "importance",
    ascending=True,
)

fig = px.bar(
    top_features,
    x="importance",
    y="feature",
    orientation="h",
    title="Random Forest Feature Importance",
    text_auto=".4f",
)

st.plotly_chart(
    fig,
    use_container_width=True,
)

st.dataframe(
    importance_df,
    use_container_width=True,
    hide_index=True,
)

st.download_button(
    "Download Feature Importance",
    importance_df.to_csv(index=False),
    file_name=f"{label_rule}_feature_importance.csv",
    mime="text/csv",
)
