
import streamlit as st

from src.database.init_db import initialize_database

# Page configuration
st.set_page_config(
    page_title="Nameera Style Research App",
    page_icon="📊",
    layout="wide"
)

# Initialize database
initialize_database()

# Application header
st.title("Nameera Style Research App")

st.subheader(
    "Data Demand Analysis & Inventory Priority Classification"
)

st.write(
    """
    Aplikasi demonstrasi penelitian untuk menganalisis
    permintaan produk dan mengklasifikasikan prioritas
    persediaan menggunakan Machine Learning.
    """
)

st.divider()

# Initial dashboard
col1, col2, col3 = st.columns(3)

col1.metric("Total Transactions", "0")
col2.metric("Total Products", "0")
col3.metric("Total SKU", "0")

st.info(
    "Silakan import dataset untuk memulai analisis penelitian."
)

st.caption("Nameera Style Research Application | 2026")
